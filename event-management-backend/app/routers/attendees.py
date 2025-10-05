from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import math

from app.database import get_db
from app.schemas import (
    AttendeeCreate,
    AttendeeResponse,
    AttendeeListResponse,
    SuccessResponse
)
from app.services import AttendeeService

router = APIRouter(prefix="/events", tags=["attendees"])


@router.post("/{event_id}/register", response_model=AttendeeResponse, status_code=201)
async def register_attendee(
    event_id: int,
    attendee_data: AttendeeCreate,
    db: Session = Depends(get_db)
):
    """Register an attendee for a specific event"""
    try:
        attendee, message = AttendeeService.register_attendee(db, event_id, attendee_data)
        
        if attendee is None:
            raise HTTPException(status_code=400, detail=message)
        
        return attendee
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{event_id}/attendees", response_model=AttendeeListResponse)
async def get_event_attendees(
    event_id: int,
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """Get all attendees for a specific event with pagination"""
    try:
        skip = (page - 1) * per_page
        attendees, total, error_message = AttendeeService.get_attendees(db, event_id, skip, per_page)
        
        if error_message:
            raise HTTPException(status_code=404, detail=error_message)
        
        total_pages = math.ceil(total / per_page) if total > 0 else 1
        
        return AttendeeListResponse(
            attendees=attendees,
            total=total,
            page=page,
            per_page=per_page,
            total_pages=total_pages
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{event_id}/attendees/{attendee_id}", response_model=SuccessResponse)
async def unregister_attendee(
    event_id: int,
    attendee_id: int,
    db: Session = Depends(get_db)
):
    """Unregister an attendee from an event"""
    try:
        success, message = AttendeeService.unregister_attendee(db, event_id, attendee_id)
        
        if not success:
            raise HTTPException(status_code=404, detail=message)
        
        return SuccessResponse(message=message)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
