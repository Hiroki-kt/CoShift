"""
Pydantic schemas for API request/response models
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import date, time, datetime
from uuid import UUID


# Base schemas
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True


# Organization schemas
class OrganizationBase(BaseSchema):
    name: str


class OrganizationCreate(OrganizationBase):
    pass


class Organization(OrganizationBase):
    id: UUID
    created_at: datetime
    updated_at: datetime


# Unit schemas
class UnitBase(BaseSchema):
    name: str


class UnitCreate(UnitBase):
    organization_id: UUID


class Unit(UnitBase):
    id: UUID
    organization_id: UUID
    created_at: datetime
    updated_at: datetime


# Employee schemas
class EmployeeBase(BaseSchema):
    name: str
    role: str
    skills: List[str] = []
    is_active: bool = True


class EmployeeCreate(EmployeeBase):
    unit_id: UUID


class Employee(EmployeeBase):
    id: UUID
    unit_id: UUID
    created_at: datetime
    updated_at: datetime


# Shift Type schemas
class ShiftTypeBase(BaseSchema):
    code: str
    name: str
    start_time: time
    end_time: time
    min_required: int = 1
    max_required: int = 10


class ShiftTypeCreate(ShiftTypeBase):
    unit_id: UUID


class ShiftType(ShiftTypeBase):
    id: UUID
    unit_id: UUID
    created_at: datetime
    updated_at: datetime


# Constraint DSL schemas
class ConstraintDSL(BaseSchema):
    unit_id: UUID
    hards: List[Dict[str, Any]] = []
    softs: List[Dict[str, Any]] = []
    horizon: Dict[str, str]  # {"start": "2025-09-08", "end": "2025-09-21"}


# Constraint parsing schemas
class ConstraintParseRequest(BaseSchema):
    free_text: str
    unit_id: UUID


class ConstraintParseResponse(BaseSchema):
    dsl: ConstraintDSL
    warnings: List[str] = []
    errors: List[str] = []


# Solver schemas
class SolverRequest(BaseSchema):
    unit_id: UUID
    horizon: Dict[str, str]
    dsl: Optional[ConstraintDSL] = None
    dsl_id: Optional[UUID] = None


class SolverResponse(BaseSchema):
    job_id: UUID
    status: str
    message: str


class SolverJobStatus(BaseSchema):
    id: UUID
    status: str  # 'pending', 'running', 'completed', 'failed'
    progress: Optional[float] = None
    metrics: Dict[str, Any] = {}
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


# Assignment schemas
class AssignmentDraftBase(BaseSchema):
    date: date
    shift_type_id: UUID
    employee_id: UUID
    source: str = "solver"
    score: float = 0.0


class AssignmentDraft(AssignmentDraftBase):
    id: UUID
    unit_id: UUID
    created_at: datetime


class AssignmentBase(BaseSchema):
    date: date
    shift_type_id: UUID
    employee_id: UUID


class Assignment(AssignmentBase):
    id: UUID
    unit_id: UUID
    approved_by: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    created_at: datetime


# Schedule schemas
class ScheduleView(BaseSchema):
    unit_id: UUID
    date_range: Dict[str, str]
    assignments: List[AssignmentDraft]
    violations: List[Dict[str, Any]] = []
    employees: List[Employee] = []
    shift_types: List[ShiftType] = []


class ScheduleEditRequest(BaseSchema):
    changes: List[
        Dict[str, Any]
    ]  # [{"date": "2025-09-12", "from": {"emp": "e3", "shift": "N"}, "to": {"emp": "e7", "shift": "N"}}]


# Violation schemas
class ViolationBase(BaseSchema):
    rule_id: UUID
    severity: str  # 'error', 'warning', 'info'
    details: Dict[str, Any] = {}


class Violation(ViolationBase):
    id: UUID
    draft_id: Optional[UUID] = None
    assignment_id: Optional[UUID] = None
    created_at: datetime


# Preference schemas
class PreferenceBase(BaseSchema):
    date: date
    shift_type_id: Optional[UUID] = None
    weight: int  # positive for prefer, negative for avoid


class PreferenceCreate(PreferenceBase):
    employee_id: UUID


class Preference(PreferenceBase):
    id: UUID
    employee_id: UUID
    created_at: datetime


# Constraint rule schemas
class ConstraintRuleBase(BaseSchema):
    type: str  # 'hard' or 'soft'
    name: str
    params: Dict[str, Any] = {}
    weight: int = 1
    is_active: bool = True


class ConstraintRuleCreate(ConstraintRuleBase):
    unit_id: UUID


class ConstraintRule(ConstraintRuleBase):
    id: UUID
    unit_id: UUID
    version: int
    created_at: datetime
    updated_at: datetime


# Suggestion schemas
class SuggestionRequest(BaseSchema):
    unit_id: UUID
    changes: List[Dict[str, Any]]
    current_violations: List[Dict[str, Any]] = []
    history_hints: List[Dict[str, Any]] = []


class SuggestionResponse(BaseSchema):
    suggested_rules: List[Dict[str, Any]] = []
    explanations: List[str] = []
    confidence: float = 0.0


# Change request schemas
class ChangeRequestBase(BaseSchema):
    from_employee_id: UUID
    to_employee_id: UUID
    date: date
    shift_type_id: UUID


class ChangeRequestCreate(ChangeRequestBase):
    pass


class ChangeRequest(ChangeRequestBase):
    id: UUID
    status: str  # 'pending', 'approved', 'rejected'
    reviewed_by: Optional[UUID] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime


# Audit event schemas
class AuditEventBase(BaseSchema):
    action: str
    entity_type: str
    entity_id: UUID
    before_data: Optional[Dict[str, Any]] = None
    after_data: Optional[Dict[str, Any]] = None


class AuditEvent(AuditEventBase):
    id: UUID
    actor: Optional[UUID] = None
    created_at: datetime
