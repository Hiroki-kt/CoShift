"""
Solver Service - handles OR-Tools CP-SAT optimization
"""

import uuid
from datetime import datetime, date
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from ortools.sat.python import cp_model

from app.models import SolveJob, Unit, Employee, ShiftType, AssignmentDraft
from app.schemas import SolverJobStatus, ConstraintDSL


class SolverService:
    """Service for OR-Tools CP-SAT optimization"""

    def __init__(self):
        self.model = None
        self.solver = None

    async def start_solve_job(
        self,
        unit_id: str,
        horizon: Dict[str, str],
        dsl: Optional[ConstraintDSL],
        db: Session,
    ) -> str:
        """
        Start a new solve job
        """
        # Create solve job record
        job = SolveJob(
            id=uuid.uuid4(),
            unit_id=unit_id,
            status="pending",
            requested_by=uuid.uuid4(),  # TODO: Get from auth context
            created_at=datetime.utcnow(),
        )

        db.add(job)
        db.commit()

        # Start solving in background (for now, synchronous)
        try:
            result = await self._solve_schedule(unit_id, horizon, dsl, db)

            # Update job status
            job.status = "completed"
            job.completed_at = datetime.utcnow()
            job.metrics = result.get("metrics", {})
            job.artifacts = result.get("artifacts", {})

        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()

        db.commit()
        return str(job.id)

    async def get_job_status(self, job_id: str, db: Session) -> Optional[SolverJobStatus]:
        """Get solve job status"""
        job = db.query(SolveJob).filter(SolveJob.id == job_id).first()

        if not job:
            return None

        return SolverJobStatus(
            id=job.id,
            status=job.status,
            metrics=job.metrics or {},
            error_message=job.error_message,
            started_at=job.started_at,
            completed_at=job.completed_at,
        )

    async def get_job_result(self, job_id: str, db: Session) -> Optional[Dict[str, Any]]:
        """Get solve job result"""
        job = db.query(SolveJob).filter(SolveJob.id == job_id).first()

        if not job or job.status != "completed":
            return None

        return {
            "job_id": str(job.id),
            "metrics": job.metrics or {},
            "artifacts": job.artifacts or {},
        }

    async def cancel_job(self, job_id: str, db: Session) -> bool:
        """Cancel a solve job"""
        job = db.query(SolveJob).filter(SolveJob.id == job_id).first()

        if not job or job.status not in ["pending", "running"]:
            return False

        job.status = "failed"
        job.error_message = "Cancelled by user"
        job.completed_at = datetime.utcnow()

        db.commit()
        return True

    async def _solve_schedule(
        self,
        unit_id: str,
        horizon: Dict[str, str],
        dsl: Optional[ConstraintDSL],
        db: Session,
    ) -> Dict[str, Any]:
        """
        Solve the schedule optimization problem
        """
        # Load data
        unit = db.query(Unit).filter(Unit.id == unit_id).first()
        if not unit:
            raise ValueError(f"Unit {unit_id} not found")

        employees = db.query(Employee).filter(Employee.unit_id == unit_id, Employee.is_active).all()

        shift_types = db.query(ShiftType).filter(ShiftType.unit_id == unit_id).all()

        # Parse horizon
        start_date = datetime.strptime(horizon["start"], "%Y-%m-%d").date()
        end_date = datetime.strptime(horizon["end"], "%Y-%m-%d").date()

        # Generate days
        days = []
        current_date = start_date
        while current_date <= end_date:
            days.append(current_date)
            current_date = date(current_date.year, current_date.month, current_date.day + 1)

        # Create CP-SAT model
        model = cp_model.CpModel()

        # Decision variables: x[employee, day, shift_type] = 1 if assigned
        x = {}
        for employee in employees:
            for day in days:
                for shift_type in shift_types:
                    x[employee.id, day, shift_type.id] = model.NewBoolVar(f"x_{employee.id}_{day}_{shift_type.id}")

        # Hard constraints
        self._add_hard_constraints(model, x, employees, days, shift_types, dsl)

        # Soft constraints (objective function)
        objective_terms = self._add_soft_constraints(model, x, employees, days, shift_types, dsl)

        # Minimize objective
        if objective_terms:
            model.Minimize(sum(objective_terms))

        # Solve
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 30.0  # 30 second timeout

        status = solver.Solve(model)

        if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
            # Extract solution
            assignments = self._extract_solution(solver, x, employees, days, shift_types)

            # Save assignments to database
            await self._save_assignments(unit_id, assignments, db)

            return {
                "status": "optimal" if status == cp_model.OPTIMAL else "feasible",
                "metrics": {
                    "objective_value": solver.ObjectiveValue(),
                    "solve_time": solver.WallTime(),
                    "num_assignments": len(assignments),
                },
                "artifacts": {"assignments": assignments},
            }
        else:
            raise ValueError(f"Solver failed with status: {status}")

    def _add_hard_constraints(
        self,
        model: cp_model.CpModel,
        x: Dict,
        employees: List[Employee],
        days: List[date],
        shift_types: List[ShiftType],
        dsl: Optional[ConstraintDSL],
    ):
        """Add hard constraints to the model"""

        # 1. Coverage constraint: minimum staff per shift
        for day in days:
            for shift_type in shift_types:
                assigned = [x[emp.id, day, shift_type.id] for emp in employees]
                model.Add(sum(assigned) >= shift_type.min_required)
                model.Add(sum(assigned) <= shift_type.max_required)

        # 2. One shift per day per employee
        for employee in employees:
            for day in days:
                shifts = [x[employee.id, day, shift.id] for shift in shift_types]
                model.Add(sum(shifts) <= 1)

        # 3. Apply DSL hard constraints
        if dsl and dsl.hards:
            for hard_constraint in dsl.hards:
                self._apply_constraint(model, x, employees, days, shift_types, hard_constraint, "hard")

    def _add_soft_constraints(
        self,
        model: cp_model.CpModel,
        x: Dict,
        employees: List[Employee],
        days: List[date],
        shift_types: List[ShiftType],
        dsl: Optional[ConstraintDSL],
    ) -> List:
        """Add soft constraints and return objective terms"""
        objective_terms = []

        # Apply DSL soft constraints
        if dsl and dsl.softs:
            for soft_constraint in dsl.softs:
                terms = self._apply_constraint(model, x, employees, days, shift_types, soft_constraint, "soft")
                objective_terms.extend(terms)

        return objective_terms

    def _apply_constraint(
        self,
        model: cp_model.CpModel,
        x: Dict,
        employees: List[Employee],
        days: List[date],
        shift_types: List[ShiftType],
        constraint: Dict[str, Any],
        constraint_type: str,
    ) -> List:
        """Apply a specific constraint"""
        name = constraint["name"]
        params = constraint["params"]
        weight = constraint.get("weight", 1)

        objective_terms = []

        if name == "min_staff_per_shift":
            # Already handled in hard constraints
            pass

        elif name == "no_consecutive_night":
            # No consecutive night shifts
            night_shift = next((st for st in shift_types if st.code == "N"), None)
            if night_shift:
                target_employees = self._get_target_employees(params["employee_ids"], employees)
                for employee in target_employees:
                    for i in range(len(days) - 1):
                        # x[emp, day_i, night] + x[emp, day_i+1, night] <= 1
                        model.Add(
                            x[employee.id, days[i], night_shift.id] + x[employee.id, days[i + 1], night_shift.id] <= 1
                        )

        elif name == "max_shifts_per_week":
            # Maximum shifts per week
            max_shifts = params["max"]
            target_employees = self._get_target_employees(params["employee_ids"], employees)

            for employee in target_employees:
                # Group days by week
                weeks = self._group_days_by_week(days)
                for week_days in weeks:
                    week_shifts = []
                    for day in week_days:
                        for shift_type in shift_types:
                            week_shifts.append(x[employee.id, day, shift_type.id])
                    model.Add(sum(week_shifts) <= max_shifts)

        elif name == "prefer_day_shift":
            # Prefer day shifts (soft constraint)
            day_shift = next((st for st in shift_types if st.code == "D"), None)
            if day_shift:
                target_employees = self._get_target_employees(params["employee_ids"], employees)
                for employee in target_employees:
                    for day in days:
                        # Penalty for not getting day shift
                        penalty = model.NewIntVar(0, 1, f"penalty_{employee.id}_{day}")
                        model.Add(penalty == 1 - x[employee.id, day, day_shift.id])
                        objective_terms.append(weight * penalty)

        elif name == "avoid_pair":
            # Avoid pairing specific employees
            emp_a_id = params["a"]
            emp_b_id = params["b"]
            emp_a = next((emp for emp in employees if emp.id == emp_a_id), None)
            emp_b = next((emp for emp in employees if emp.id == emp_b_id), None)

            if emp_a and emp_b:
                for day in days:
                    for shift_type in shift_types:
                        # Penalty if both assigned to same shift
                        penalty = model.NewIntVar(0, 1, f"pair_penalty_{day}_{shift_type.id}")
                        model.Add(penalty >= x[emp_a.id, day, shift_type.id] + x[emp_b.id, day, shift_type.id] - 1)
                        objective_terms.append(weight * penalty)

        return objective_terms

    def _get_target_employees(self, employee_ids: str, employees: List[Employee]) -> List[Employee]:
        """Get target employees based on employee_ids parameter"""
        if employee_ids == "ALL":
            return employees
        else:
            return [emp for emp in employees if str(emp.id) in employee_ids]

    def _group_days_by_week(self, days: List[date]) -> List[List[date]]:
        """Group days by week (Monday to Sunday)"""
        weeks = []
        current_week = []

        for day in days:
            if day.weekday() == 0 and current_week:  # Monday
                weeks.append(current_week)
                current_week = [day]
            else:
                current_week.append(day)

        if current_week:
            weeks.append(current_week)

        return weeks

    def _extract_solution(
        self,
        solver: cp_model.CpSolver,
        x: Dict,
        employees: List[Employee],
        days: List[date],
        shift_types: List[ShiftType],
    ) -> List[Dict[str, Any]]:
        """Extract solution from solver"""
        assignments = []

        for employee in employees:
            for day in days:
                for shift_type in shift_types:
                    if solver.Value(x[employee.id, day, shift_type.id]) == 1:
                        assignments.append(
                            {
                                "employee_id": str(employee.id),
                                "date": day.isoformat(),
                                "shift_type_id": str(shift_type.id),
                                "source": "solver",
                                "score": 1.0,
                            }
                        )

        return assignments

    async def _save_assignments(self, unit_id: str, assignments: List[Dict[str, Any]], db: Session):
        """Save assignments to database"""
        # Clear existing drafts for this unit and date range
        if assignments:
            start_date = min(assignment["date"] for assignment in assignments)
            end_date = max(assignment["date"] for assignment in assignments)

            db.query(AssignmentDraft).filter(
                AssignmentDraft.unit_id == unit_id,
                AssignmentDraft.date >= start_date,
                AssignmentDraft.date <= end_date,
            ).delete()

        # Save new assignments
        for assignment in assignments:
            draft = AssignmentDraft(
                unit_id=unit_id,
                date=datetime.strptime(assignment["date"], "%Y-%m-%d").date(),
                shift_type_id=assignment["shift_type_id"],
                employee_id=assignment["employee_id"],
                source=assignment["source"],
                score=assignment["score"],
            )
            db.add(draft)

        db.commit()
