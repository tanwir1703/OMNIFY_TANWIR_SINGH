from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from typing import List, Optional, Tuple
from datetime import datetime
import pytz

from app.models import Event, Attendee
from app.schemas import EventCreate, EventUpdate, AttendeeCreate


class EventService:
    @staticmethod
    def create_event(db: Session, event_data: EventCreate) -> Event:
        """Create a new event"""
        db_event = Event(**event_data.dict())
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        return db_event

    @staticmethod
    def get_events(
        db: Session, 
        skip: int = 0, 
        limit: int = 10, 
        upcoming_only: bool = True
    ) -> Tuple[List[Event], int]:
        """Get events with pagination"""
        query = db.query(Event)
        
        if upcoming_only:
            now = datetime.now(pytz.timezone('Asia/Kolkata'))
            query = query.filter(Event.start_time > now)
        
        query = query.order_by(Event.start_time)
        total = query.count()
        events = query.offset(skip).limit(limit).all()
        
        return events, total

    @staticmethod
    def get_event_by_id(db: Session, event_id: int) -> Optional[Event]:
        """Get event by ID"""
        return db.query(Event).filter(Event.id == event_id).first()

    @staticmethod
    def update_event(db: Session, event_id: int, event_data: EventUpdate) -> Optional[Event]:
        """Update an event"""
        db_event = db.query(Event).filter(Event.id == event_id).first()
        if not db_event:
            return None
        
        update_data = event_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_event, field, value)
        
        db.commit()
        db.refresh(db_event)
        return db_event

    @staticmethod
    def delete_event(db: Session, event_id: int) -> bool:
        """Delete an event"""
        db_event = db.query(Event).filter(Event.id == event_id).first()
        if not db_event:
            return False
        
        db.delete(db_event)
        db.commit()
        return True


class AttendeeService:
    @staticmethod
    def register_attendee(db: Session, event_id: int, attendee_data: AttendeeCreate) -> Tuple[Optional[Attendee], str]:
        """Register an attendee for an event"""
        # Check if event exists
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            return None, "Event not found"
        
        # Check if event is full
        if event.is_full:
            return None, "Event is at maximum capacity"
        
        # Check if attendee is already registered
        existing_attendee = db.query(Attendee).filter(
            and_(Attendee.event_id == event_id, Attendee.email == attendee_data.email)
        ).first()
        
        if existing_attendee:
            return None, "Email already registered for this event"
        
        # Create attendee
        db_attendee = Attendee(**attendee_data.dict(), event_id=event_id)
        db.add(db_attendee)
        db.commit()
        db.refresh(db_attendee)
        
        return db_attendee, "Successfully registered"

    @staticmethod
    def get_attendees(
        db: Session, 
        event_id: int, 
        skip: int = 0, 
        limit: int = 10
    ) -> Tuple[List[Attendee], int, Optional[str]]:
        """Get attendees for an event with pagination"""
        # Check if event exists
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            return [], 0, "Event not found"
        
        query = db.query(Attendee).filter(Attendee.event_id == event_id)
        query = query.order_by(Attendee.created_at.desc())
        
        total = query.count()
        attendees = query.offset(skip).limit(limit).all()
        
        return attendees, total, None

    @staticmethod
    def get_attendee_by_email(db: Session, event_id: int, email: str) -> Optional[Attendee]:
        """Get attendee by email for a specific event"""
        return db.query(Attendee).filter(
            and_(Attendee.event_id == event_id, Attendee.email == email)
        ).first()

    @staticmethod
    def unregister_attendee(db: Session, event_id: int, attendee_id: int) -> Tuple[bool, str]:
        """Unregister an attendee from an event"""
        attendee = db.query(Attendee).filter(
            and_(Attendee.id == attendee_id, Attendee.event_id == event_id)
        ).first()
        
        if not attendee:
            return False, "Attendee not found"
        
        db.delete(attendee)
        db.commit()
        return True, "Successfully unregistered"
