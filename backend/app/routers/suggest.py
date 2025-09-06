"""
Suggestion API router - handles constraint suggestions from manual edits
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import SuggestionRequest, SuggestionResponse
from app.services.suggestion_service import SuggestionService

router = APIRouter()


@router.post("/constraints", response_model=SuggestionResponse)
async def suggest_constraints(request: SuggestionRequest, db: Session = Depends(get_db)):
    """
    Generate constraint suggestions based on manual edits and violations
    """
    try:
        suggestion_service = SuggestionService()

        suggestions = await suggestion_service.generate_constraint_suggestions(
            unit_id=request.unit_id,
            changes=request.changes,
            current_violations=request.current_violations,
            history_hints=request.history_hints,
            db=db,
        )

        return suggestions

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate suggestions: {str(e)}")


@router.post("/optimization")
async def suggest_optimization(request: SuggestionRequest, db: Session = Depends(get_db)):
    """
    Suggest optimization improvements for the current schedule
    """
    try:
        suggestion_service = SuggestionService()

        suggestions = await suggestion_service.generate_optimization_suggestions(
            unit_id=request.unit_id,
            changes=request.changes,
            current_violations=request.current_violations,
            history_hints=request.history_hints,
            db=db,
        )

        return suggestions

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate optimization suggestions: {str(e)}",
        )


@router.get("/patterns/{unit_id}")
async def get_scheduling_patterns(unit_id: str, db: Session = Depends(get_db)):
    """
    Analyze and return scheduling patterns for a unit
    """
    try:
        suggestion_service = SuggestionService()

        patterns = await suggestion_service.analyze_patterns(unit_id, db)

        return patterns

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze patterns: {str(e)}")
