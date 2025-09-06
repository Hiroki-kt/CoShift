"""
Solver API router - handles OR-Tools optimization
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import SolverRequest, SolverResponse, SolverJobStatus
from app.services.solver_service import SolverService

router = APIRouter()


@router.post("/solve", response_model=SolverResponse)
async def solve_schedule(
    request: SolverRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Start solving a schedule optimization problem
    """
    try:
        solver_service = SolverService()

        # Start solving job
        job_id = await solver_service.start_solve_job(
            unit_id=request.unit_id, horizon=request.horizon, dsl=request.dsl, db=db
        )

        return SolverResponse(job_id=job_id, status="pending", message="Solve job started successfully")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start solve job: {str(e)}")


@router.get("/jobs/{job_id}", response_model=SolverJobStatus)
async def get_solve_job_status(job_id: str, db: Session = Depends(get_db)):
    """
    Get the status of a solve job
    """
    try:
        solver_service = SolverService()
        job_status = await solver_service.get_job_status(job_id, db)

        if not job_status:
            raise HTTPException(status_code=404, detail="Job not found")

        return job_status

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get job status: {str(e)}")


@router.get("/jobs/{job_id}/result")
async def get_solve_job_result(job_id: str, db: Session = Depends(get_db)):
    """
    Get the result of a completed solve job
    """
    try:
        solver_service = SolverService()
        result = await solver_service.get_job_result(job_id, db)

        if not result:
            raise HTTPException(status_code=404, detail="Job not found or not completed")

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get job result: {str(e)}")


@router.delete("/jobs/{job_id}")
async def cancel_solve_job(job_id: str, db: Session = Depends(get_db)):
    """
    Cancel a running solve job
    """
    try:
        solver_service = SolverService()
        success = await solver_service.cancel_job(job_id, db)

        if not success:
            raise HTTPException(status_code=404, detail="Job not found or cannot be cancelled")

        return {"message": "Job cancelled successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to cancel job: {str(e)}")
