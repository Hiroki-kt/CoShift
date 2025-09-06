"""
Schedules API router - handles schedule management and editing
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas import ScheduleView, ScheduleEditRequest, Violation
from app.services.schedule_service import ScheduleService

router = APIRouter()


@router.get("/{draft_id}", response_model=ScheduleView)
async def get_schedule(draft_id: str, db: Session = Depends(get_db)):
    """
    Get a schedule draft with assignments and violations
    """
    try:
        schedule_service = ScheduleService()
        schedule = await schedule_service.get_schedule(draft_id, db)

        if not schedule:
            raise HTTPException(status_code=404, detail="Schedule not found")

        return schedule

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get schedule: {str(e)}")


@router.patch("/{draft_id}/edit")
async def edit_schedule(draft_id: str, edit_request: ScheduleEditRequest, db: Session = Depends(get_db)):
    """
    Apply manual edits to a schedule draft
    """
    try:
        schedule_service = ScheduleService()
        result = await schedule_service.apply_edits(draft_id=draft_id, changes=edit_request.changes, db=db)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to edit schedule: {str(e)}")


@router.post("/{draft_id}/apply")
async def apply_schedule(draft_id: str, db: Session = Depends(get_db)):
    """
    Apply a schedule draft to create final assignments
    """
    try:
        schedule_service = ScheduleService()
        result = await schedule_service.apply_schedule(draft_id, db)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to apply schedule: {str(e)}")


@router.get("/{draft_id}/violations", response_model=List[Violation])
async def get_schedule_violations(draft_id: str, db: Session = Depends(get_db)):
    """
    Get all violations for a schedule draft
    """
    try:
        schedule_service = ScheduleService()
        violations = await schedule_service.get_violations(draft_id, db)

        return violations

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get violations: {str(e)}")


@router.post("/{draft_id}/validate")
async def validate_schedule(draft_id: str, db: Session = Depends(get_db)):
    """
    Validate a schedule and return violations
    """
    try:
        schedule_service = ScheduleService()
        violations = await schedule_service.validate_schedule(draft_id, db)

        return {
            "violations": violations,
            "is_valid": len([v for v in violations if v.get("severity") == "error"]) == 0,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to validate schedule: {str(e)}")


@router.get("/{draft_id}/export/ical")
async def export_schedule_ical(draft_id: str, db: Session = Depends(get_db)):
    """
    Export schedule as iCal format
    """
    try:
        schedule_service = ScheduleService()
        ical_content = await schedule_service.export_ical(draft_id, db)

        return {"content": ical_content, "filename": f"schedule_{draft_id}.ics"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export iCal: {str(e)}")


@router.get("/{draft_id}/export/csv")
async def export_schedule_csv(draft_id: str, db: Session = Depends(get_db)):
    """
    Export schedule as CSV format
    """
    try:
        schedule_service = ScheduleService()
        csv_content = await schedule_service.export_csv(draft_id, db)

        return {"content": csv_content, "filename": f"schedule_{draft_id}.csv"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export CSV: {str(e)}")
