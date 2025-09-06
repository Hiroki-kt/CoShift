"""
Constraints API router - handles constraint parsing and management
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas import (
    ConstraintParseRequest,
    ConstraintParseResponse,
    ConstraintRule,
    ConstraintRuleCreate,
)
from app.services.constraint_parser import ConstraintParserService
from app.services.llm_service import LLMService

router = APIRouter()


@router.post("/parse", response_model=ConstraintParseResponse)
async def parse_constraints(request: ConstraintParseRequest, db: Session = Depends(get_db)):
    """
    Parse natural language constraints into structured DSL
    """
    try:
        # Initialize services
        llm_service = LLMService()
        parser_service = ConstraintParserService(llm_service)

        # Parse constraints
        result = await parser_service.parse_constraints(free_text=request.free_text, unit_id=request.unit_id, db=db)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse constraints: {str(e)}")


@router.get("/rules/{unit_id}", response_model=List[ConstraintRule])
async def get_constraint_rules(unit_id: str, db: Session = Depends(get_db)):
    """
    Get all constraint rules for a unit
    """
    # TODO: Implement constraint rules retrieval
    return []


@router.post("/rules", response_model=ConstraintRule)
async def create_constraint_rule(rule: ConstraintRuleCreate, db: Session = Depends(get_db)):
    """
    Create a new constraint rule
    """
    # TODO: Implement constraint rule creation
    pass


@router.get("/templates")
async def get_constraint_templates():
    """
    Get available constraint templates for the parser
    """
    return {
        "templates": [
            {
                "name": "min_staff_per_shift",
                "description": "Minimum staff required per shift",
                "example": "夜勤は最低3名必要",
                "params": {"shift_type": "string", "min": "integer"},
            },
            {
                "name": "no_consecutive_night",
                "description": "No consecutive night shifts",
                "example": "連続夜勤は禁止",
                "params": {"employee_ids": "array|ALL", "max": "integer"},
            },
            {
                "name": "max_shifts_per_week",
                "description": "Maximum shifts per week per employee",
                "example": "週5回まで",
                "params": {"employee_ids": "array|ALL", "max": "integer"},
            },
            {
                "name": "prefer_day_shift",
                "description": "Prefer day shifts for specific employees",
                "example": "e3とe7は日勤希望",
                "params": {"employee_ids": "array", "weight": "integer"},
            },
            {
                "name": "avoid_pair",
                "description": "Avoid pairing specific employees",
                "example": "e2とe5は一緒にしない",
                "params": {"a": "string", "b": "string", "weight": "integer"},
            },
        ]
    }
