"""
Schedule Service - handles schedule management and editing
"""

import uuid
from datetime import datetime, date
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session

from app.models import (
    AssignmentDraft,
    Assignment,
    Employee,
    ShiftType,
    ConstraintRule,
)
from app.schemas import ScheduleView


class ScheduleService:
    """Service for schedule management and editing"""

    def __init__(self):
        pass

    async def get_schedule(self, draft_id: str, db: Session) -> Optional[ScheduleView]:
        """Get a schedule draft with assignments and violations"""
        try:
            # Get draft assignments
            drafts = db.query(AssignmentDraft).filter(AssignmentDraft.id == draft_id).all()

            if not drafts:
                return None

            unit_id = drafts[0].unit_id

            # Get all assignments for the same unit and date range
            start_date = min(draft.date for draft in drafts)
            end_date = max(draft.date for draft in drafts)

            all_drafts = (
                db.query(AssignmentDraft)
                .filter(
                    AssignmentDraft.unit_id == unit_id,
                    AssignmentDraft.date >= start_date,
                    AssignmentDraft.date <= end_date,
                )
                .all()
            )

            # Get employees and shift types
            employees = db.query(Employee).filter(Employee.unit_id == unit_id).all()
            shift_types = db.query(ShiftType).filter(ShiftType.unit_id == unit_id).all()

            # Get violations
            violations = await self.get_violations(draft_id, db)

            return ScheduleView(
                unit_id=unit_id,
                date_range={
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                },
                assignments=all_drafts,
                violations=violations,
                employees=employees,
                shift_types=shift_types,
            )

        except Exception as e:
            print(f"Error getting schedule: {e}")
            return None

    async def apply_edits(self, draft_id: str, changes: List[Dict[str, Any]], db: Session) -> Dict[str, Any]:
        """Apply manual edits to a schedule draft"""
        try:
            # Get the draft to find unit_id
            draft = db.query(AssignmentDraft).filter(AssignmentDraft.id == draft_id).first()
            if not draft:
                raise ValueError("Draft not found")

            unit_id = draft.unit_id
            applied_changes = []

            for change in changes:
                date_str = change["date"]
                from_emp = change["from"]["emp"]
                to_emp = change["to"]["emp"]
                shift_code = change["to"]["shift"]

                # Find shift type by code
                shift_type = (
                    db.query(ShiftType).filter(ShiftType.unit_id == unit_id, ShiftType.code == shift_code).first()
                )

                if not shift_type:
                    continue

                # Remove old assignment
                old_draft = (
                    db.query(AssignmentDraft)
                    .filter(
                        AssignmentDraft.unit_id == unit_id,
                        AssignmentDraft.date == datetime.strptime(date_str, "%Y-%m-%d").date(),
                        AssignmentDraft.employee_id == from_emp,
                    )
                    .first()
                )

                if old_draft:
                    db.delete(old_draft)

                # Add new assignment
                new_draft = AssignmentDraft(
                    unit_id=unit_id,
                    date=datetime.strptime(date_str, "%Y-%m-%d").date(),
                    shift_type_id=shift_type.id,
                    employee_id=to_emp,
                    source="manual",
                    score=0.0,
                )
                db.add(new_draft)

                applied_changes.append(
                    {
                        "date": date_str,
                        "from": from_emp,
                        "to": to_emp,
                        "shift": shift_code,
                    }
                )

            db.commit()

            # Validate the updated schedule
            violations = await self.validate_schedule(draft_id, db)

            return {
                "applied_changes": applied_changes,
                "violations": violations,
                "is_valid": len([v for v in violations if v.get("severity") == "error"]) == 0,
            }

        except Exception as e:
            db.rollback()
            raise e

    async def apply_schedule(self, draft_id: str, db: Session) -> Dict[str, Any]:
        """Apply a schedule draft to create final assignments"""
        try:
            # Get draft assignments
            drafts = db.query(AssignmentDraft).filter(AssignmentDraft.id == draft_id).all()

            if not drafts:
                raise ValueError("Draft not found")

            unit_id = drafts[0].unit_id

            # Get all drafts for the same unit and date range
            start_date = min(draft.date for draft in drafts)
            end_date = max(draft.date for draft in drafts)

            all_drafts = (
                db.query(AssignmentDraft)
                .filter(
                    AssignmentDraft.unit_id == unit_id,
                    AssignmentDraft.date >= start_date,
                    AssignmentDraft.date <= end_date,
                )
                .all()
            )

            # Validate before applying
            violations = await self.validate_schedule(draft_id, db)
            error_violations = [v for v in violations if v.get("severity") == "error"]

            if error_violations:
                return {
                    "success": False,
                    "message": "Cannot apply schedule with errors",
                    "violations": error_violations,
                }

            # Convert drafts to assignments
            assignments_created = 0
            for draft in all_drafts:
                # Check if assignment already exists
                existing = (
                    db.query(Assignment)
                    .filter(
                        Assignment.unit_id == unit_id,
                        Assignment.date == draft.date,
                        Assignment.shift_type_id == draft.shift_type_id,
                        Assignment.employee_id == draft.employee_id,
                    )
                    .first()
                )

                if not existing:
                    assignment = Assignment(
                        unit_id=unit_id,
                        date=draft.date,
                        shift_type_id=draft.shift_type_id,
                        employee_id=draft.employee_id,
                        approved_by=uuid.uuid4(),  # TODO: Get from auth context
                        approved_at=datetime.utcnow(),
                    )
                    db.add(assignment)
                    assignments_created += 1

            db.commit()

            return {
                "success": True,
                "message": f"Schedule applied successfully. {assignments_created} assignments created.",
                "assignments_created": assignments_created,
            }

        except Exception as e:
            db.rollback()
            raise e

    async def get_violations(self, draft_id: str, db: Session) -> List[Dict[str, Any]]:
        """Get all violations for a schedule draft"""
        try:
            # Get draft to find unit_id
            draft = db.query(AssignmentDraft).filter(AssignmentDraft.id == draft_id).first()
            if not draft:
                return []

            unit_id = draft.unit_id

            # Get all drafts for the same unit and date range
            start_date = min(
                draft.date for draft in db.query(AssignmentDraft).filter(AssignmentDraft.unit_id == unit_id).all()
            )
            end_date = max(
                draft.date for draft in db.query(AssignmentDraft).filter(AssignmentDraft.unit_id == unit_id).all()
            )

            all_drafts = (
                db.query(AssignmentDraft)
                .filter(
                    AssignmentDraft.unit_id == unit_id,
                    AssignmentDraft.date >= start_date,
                    AssignmentDraft.date <= end_date,
                )
                .all()
            )

            # Get constraint rules
            rules = db.query(ConstraintRule).filter(ConstraintRule.unit_id == unit_id, ConstraintRule.is_active).all()

            violations = []

            # Check each rule
            for rule in rules:
                rule_violations = self._check_rule_violations(rule, all_drafts, db)
                violations.extend(rule_violations)

            return violations

        except Exception as e:
            print(f"Error getting violations: {e}")
            return []

    async def validate_schedule(self, draft_id: str, db: Session) -> List[Dict[str, Any]]:
        """Validate a schedule and return violations"""
        return await self.get_violations(draft_id, db)

    def _check_rule_violations(
        self, rule: ConstraintRule, drafts: List[AssignmentDraft], db: Session
    ) -> List[Dict[str, Any]]:
        """Check violations for a specific rule"""
        violations = []

        if rule.name == "min_staff_per_shift":
            violations.extend(self._check_min_staff_violations(rule, drafts, db))
        elif rule.name == "no_consecutive_night":
            violations.extend(self._check_consecutive_night_violations(rule, drafts, db))
        elif rule.name == "max_shifts_per_week":
            violations.extend(self._check_max_shifts_violations(rule, drafts, db))

        return violations

    def _check_min_staff_violations(
        self, rule: ConstraintRule, drafts: List[AssignmentDraft], db: Session
    ) -> List[Dict[str, Any]]:
        """Check minimum staff violations"""
        violations = []
        params = rule.params
        shift_type_code = params.get("shift_type")
        min_required = params.get("min", 1)

        # Group by date and shift type
        by_date_shift = {}
        for draft in drafts:
            shift_type = db.query(ShiftType).filter(ShiftType.id == draft.shift_type_id).first()
            if shift_type and shift_type.code == shift_type_code:
                key = (draft.date, shift_type.id)
                if key not in by_date_shift:
                    by_date_shift[key] = []
                by_date_shift[key].append(draft)

        # Check violations
        for (x_date, _), assignments in by_date_shift.items():
            if len(assignments) < min_required:
                violations.append(
                    {
                        "rule_id": str(rule.id),
                        "severity": "error",
                        "details": {
                            "date": x_date.isoformat(),
                            "shift_type": shift_type_code,
                            "required": min_required,
                            "assigned": len(assignments),
                        },
                    }
                )

        return violations

    def _check_consecutive_night_violations(
        self, rule: ConstraintRule, drafts: List[AssignmentDraft], db: Session
    ) -> List[Dict[str, Any]]:
        """Check consecutive night shift violations"""
        violations = []
        params = rule.params
        max_consecutive = params.get("max", 1)

        # Get night shift type
        night_shift = db.query(ShiftType).filter(ShiftType.code == "N").first()
        if not night_shift:
            return violations

        # Group by employee
        by_employee = {}
        for draft in drafts:
            if draft.shift_type_id == night_shift.id:
                if draft.employee_id not in by_employee:
                    by_employee[draft.employee_id] = []
                by_employee[draft.employee_id].append(draft.date)

        # Check consecutive violations
        for employee_id, dates in by_employee.items():
            dates.sort()
            consecutive_count = 1
            for i in range(1, len(dates)):
                if (dates[i] - dates[i - 1]).days == 1:
                    consecutive_count += 1
                    if consecutive_count > max_consecutive:
                        violations.append(
                            {
                                "rule_id": str(rule.id),
                                "severity": "error",
                                "details": {
                                    "employee_id": str(employee_id),
                                    "consecutive_count": consecutive_count,
                                    "max_allowed": max_consecutive,
                                    "dates": [d.isoformat() for d in dates[i - consecutive_count + 1 : i + 1]],
                                },
                            }
                        )
                else:
                    consecutive_count = 1

        return violations

    def _check_max_shifts_violations(
        self, rule: ConstraintRule, drafts: List[AssignmentDraft], db: Session
    ) -> List[Dict[str, Any]]:
        """Check maximum shifts per week violations"""
        violations = []
        params = rule.params
        max_shifts = params.get("max", 5)

        # Group by employee and week
        by_employee_week = {}
        for draft in drafts:
            week_start = self._get_week_start(draft.date)
            key = (draft.employee_id, week_start)
            if key not in by_employee_week:
                by_employee_week[key] = []
            by_employee_week[key].append(draft)

        # Check violations
        for (employee_id, week_start), assignments in by_employee_week.items():
            if len(assignments) > max_shifts:
                violations.append(
                    {
                        "rule_id": str(rule.id),
                        "severity": "error",
                        "details": {
                            "employee_id": str(employee_id),
                            "week_start": week_start.isoformat(),
                            "assigned_shifts": len(assignments),
                            "max_allowed": max_shifts,
                        },
                    }
                )

        return violations

    def _get_week_start(self, date: date) -> date:
        """Get the Monday of the week containing the given date"""
        days_since_monday = date.weekday()
        return date.replace(day=date.day - days_since_monday)

    async def export_ical(self, draft_id: str, db: Session) -> str:
        """Export schedule as iCal format"""
        # TODO: Implement iCal export
        return "BEGIN:VCALENDAR\nVERSION:2.0\nEND:VCALENDAR"

    async def export_csv(self, draft_id: str, db: Session) -> str:
        """Export schedule as CSV format"""
        # TODO: Implement CSV export
        return "Date,Employee,Shift\n2025-01-08,Alice,Day"
