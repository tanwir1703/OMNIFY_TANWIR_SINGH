from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import math

from app.database import get_db
from app.models import Event
from app.schemas import (
    EventCreate, 
    EventResponse, 
    EventUpdate, 
    EventListResponse,
    SuccessResponse,
    ErrorResponse
)
from app.services import EventService

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/", response_model=EventResponse, status_code=201)
async def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db)
):
    """Create a new event"""
    try:
        event = EventService.create_event(db, event_data)
        return event
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=EventListResponse)
async def get_events(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    upcoming_only: bool = Query(True, description="Show only upcoming events"),
    db: Session = Depends(get_db)
):
    """Get all events with pagination"""
    try:
        skip = (page - 1) * per_page
        events, total = EventService.get_events(db, skip, per_page, upcoming_only)
        
        total_pages = math.ceil(total / per_page) if total > 0 else 1
        
        return EventListResponse(
            events=events,
            total=total,
            page=page,
            per_page=per_page,
            total_pages=total_pages
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific event by ID"""
    event = EventService.get_event_by_id(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db)
):
    """Update an event"""
    try:
        event = EventService.update_event(db, event_id, event_data)
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        return event
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{event_id}", response_model=SuccessResponse)
async def delete_event(
    event_id: int,
    db: Session = Depends(get_db)
):
    """Delete an event"""
    success = EventService.delete_event(db, event_id)
    if not success:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return SuccessResponse(message="Event deleted successfully")
