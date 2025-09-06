"""
SQLAlchemy models for the shift scheduling system
"""

from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    ARRAY,
    DECIMAL,
    Date,
    Time,
    JSON,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.database import Base


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    units = relationship("Unit", back_populates="organization")


class Unit(Base):
    __tablename__ = "units"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="units")
    employees = relationship("Employee", back_populates="unit")
    shift_types = relationship("ShiftType", back_populates="unit")
    calendar_days = relationship("CalendarDay", back_populates="unit")
    assignment_drafts = relationship("AssignmentDraft", back_populates="unit")
    assignments = relationship("Assignment", back_populates="unit")
    constraint_rules = relationship("ConstraintRule", back_populates="unit")
    solve_jobs = relationship("SolveJob", back_populates="unit")


class Employee(Base):
    __tablename__ = "employees"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"), nullable=False)
    name = Column(String(255), nullable=False)
    role = Column(String(100), nullable=False)
    skills = Column(ARRAY(String), default=[])
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    unit = relationship("Unit", back_populates="employees")
    assignment_drafts = relationship("AssignmentDraft", back_populates="employee")
    assignments = relationship("Assignment", back_populates="employee")
    preferences = relationship("Preference", back_populates="employee")
    change_requests_from = relationship(
        "ChangeRequest",
        foreign_keys="ChangeRequest.from_employee_id",
        back_populates="from_employee",
    )
    change_requests_to = relationship(
        "ChangeRequest",
        foreign_keys="ChangeRequest.to_employee_id",
        back_populates="to_employee",
    )
    solve_jobs = relationship("SolveJob", back_populates="requested_by_employee")
    audit_events = relationship("AuditEvent", back_populates="actor_employee")


class ShiftType(Base):
    __tablename__ = "shift_types"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"), nullable=False)
    code = Column(String(10), nullable=False)
    name = Column(String(100), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    min_required = Column(Integer, default=1)
    max_required = Column(Integer, default=10)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    unit = relationship("Unit", back_populates="shift_types")
    assignment_drafts = relationship("AssignmentDraft", back_populates="shift_type")
    assignments = relationship("Assignment", back_populates="shift_type")
    preferences = relationship("Preference", back_populates="shift_type")
    change_requests = relationship("ChangeRequest", back_populates="shift_type")


class CalendarDay(Base):
    __tablename__ = "calendar_days"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"), nullable=False)
    date = Column(Date, nullable=False)
    is_holiday = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    unit = relationship("Unit", back_populates="calendar_days")


class AssignmentDraft(Base):
    __tablename__ = "assignment_drafts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"), nullable=False)
    date = Column(Date, nullable=False)
    shift_type_id = Column(UUID(as_uuid=True), ForeignKey("shift_types.id"), nullable=False)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    source = Column(String(50), default="solver")
    score = Column(DECIMAL(10, 2), default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    unit = relationship("Unit", back_populates="assignment_drafts")
    shift_type = relationship("ShiftType", back_populates="assignment_drafts")
    employee = relationship("Employee", back_populates="assignment_drafts")
    violations = relationship("Violation", back_populates="draft")


class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"), nullable=False)
    date = Column(Date, nullable=False)
    shift_type_id = Column(UUID(as_uuid=True), ForeignKey("shift_types.id"), nullable=False)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    approved_by = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    approved_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    unit = relationship("Unit", back_populates="assignments")
    shift_type = relationship("ShiftType", back_populates="assignments")
    employee = relationship("Employee", back_populates="assignments")
    approver = relationship("Employee", foreign_keys=[approved_by])
    violations = relationship("Violation", back_populates="assignment")


class Preference(Base):
    __tablename__ = "preferences"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    date = Column(Date, nullable=False)
    shift_type_id = Column(UUID(as_uuid=True), ForeignKey("shift_types.id"))
    weight = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    employee = relationship("Employee", back_populates="preferences")
    shift_type = relationship("ShiftType", back_populates="preferences")


class ConstraintRule(Base):
    __tablename__ = "constraint_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"), nullable=False)
    type = Column(String(10), nullable=False)  # 'hard' or 'soft'
    name = Column(String(100), nullable=False)
    params = Column(JSON, nullable=False, default={})
    weight = Column(Integer, default=1)
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    unit = relationship("Unit", back_populates="constraint_rules")
    violations = relationship("Violation", back_populates="rule")


class Violation(Base):
    __tablename__ = "violations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    draft_id = Column(UUID(as_uuid=True), ForeignKey("assignment_drafts.id"))
    assignment_id = Column(UUID(as_uuid=True), ForeignKey("assignments.id"))
    rule_id = Column(UUID(as_uuid=True), ForeignKey("constraint_rules.id"), nullable=False)
    severity = Column(String(20), nullable=False)  # 'error', 'warning', 'info'
    details = Column(JSON, nullable=False, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    draft = relationship("AssignmentDraft", back_populates="violations")
    assignment = relationship("Assignment", back_populates="violations")
    rule = relationship("ConstraintRule", back_populates="violations")


class ChangeRequest(Base):
    __tablename__ = "change_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    to_employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    date = Column(Date, nullable=False)
    shift_type_id = Column(UUID(as_uuid=True), ForeignKey("shift_types.id"), nullable=False)
    status = Column(String(20), default="pending")  # 'pending', 'approved', 'rejected'
    reviewed_by = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    reviewed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    from_employee = relationship(
        "Employee",
        foreign_keys=[from_employee_id],
        back_populates="change_requests_from",
    )
    to_employee = relationship("Employee", foreign_keys=[to_employee_id], back_populates="change_requests_to")
    shift_type = relationship("ShiftType", back_populates="change_requests")
    reviewer = relationship("Employee", foreign_keys=[reviewed_by])


class SolveJob(Base):
    __tablename__ = "solve_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"), nullable=False)
    status = Column(String(20), default="pending")  # 'pending', 'running', 'completed', 'failed'
    requested_by = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    metrics = Column(JSON, default={})
    artifacts = Column(JSON, default={})
    error_message = Column(Text)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    unit = relationship("Unit", back_populates="solve_jobs")
    requested_by_employee = relationship("Employee", back_populates="solve_jobs")


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    before_data = Column(JSON)
    after_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    actor_employee = relationship("Employee", back_populates="audit_events")
