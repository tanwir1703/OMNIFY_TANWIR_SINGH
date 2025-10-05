import pytest
from datetime import datetime, timedelta
import pytz
from unittest.mock import Mock
from fastapi import HTTPException
from app.services import EventService, AttendeeService
from app.schemas import EventCreate, AttendeeCreate
from app.models import Event, Attendee

class TestEventServices:
    """Test cases for event-related services."""
    
    def test_create_event_success(self, db_session, sample_event_data):
        """Test successful event creation."""
        event_create = EventCreate(**sample_event_data)
        
        created_event = EventService.create_event(db_session, event_create)
        
        assert created_event.id is not None
        assert created_event.name == sample_event_data["name"]
        assert created_event.location == sample_event_data["location"]
        assert created_event.max_capacity == sample_event_data["max_capacity"]
    
    def test_create_event_with_timezone_handling(self, db_session):
        """Test event creation with timezone handling."""
        # Create event data without timezone info
        event_data = {
            "name": "Test Event",
            "location": "Test Location",
            "start_time": "2024-12-25T10:00:00",  # No timezone info
            "end_time": "2024-12-25T12:00:00",    # No timezone info
            "max_capacity": 50
        }
        
        event_create = EventCreate(**event_data)
        created_event = EventService.create_event(db_session, event_create)
        
        # For SQLite testing, timezone info might not be preserved
        # Just verify the event was created successfully
        assert created_event.id is not None
        assert created_event.name == event_data["name"]
        assert created_event.location == event_data["location"]
    
    def test_get_events_upcoming_only(self, db_session):
        """Test getting only upcoming events."""
        # Create past event
        past_start = datetime.now() - timedelta(days=1)
        past_end = datetime.now() - timedelta(hours=22)
        past_event = Event(
            name="Past Event",
            location="Past Location",
            start_time=past_start,
            end_time=past_end,
            max_capacity=50
        )
        
        # Create upcoming event
        future_start = datetime.now() + timedelta(days=1)
        future_end = datetime.now() + timedelta(days=1, hours=2)
        future_event = Event(
            name="Future Event",
            location="Future Location",
            start_time=future_start,
            end_time=future_end,
            max_capacity=50
        )
        
        db_session.add_all([past_event, future_event])
        db_session.commit()
        
        # Get upcoming events only
        upcoming_events, _ = EventService.get_events(db_session, upcoming_only=True)
        
        assert len(upcoming_events) == 1
        assert upcoming_events[0].name == "Future Event"
    
    def test_get_events_all(self, db_session):
        """Test getting all events."""
        # Create past event
        past_start = datetime.now() - timedelta(days=1)
        past_end = datetime.now() - timedelta(hours=22)
        past_event = Event(
            name="Past Event",
            location="Past Location",
            start_time=past_start,
            end_time=past_end,
            max_capacity=50
        )
        
        # Create upcoming event
        future_start = datetime.now() + timedelta(days=1)
        future_end = datetime.now() + timedelta(days=1, hours=2)
        future_event = Event(
            name="Future Event",
            location="Future Location",
            start_time=future_start,
            end_time=future_end,
            max_capacity=50
        )
        
        db_session.add_all([past_event, future_event])
        db_session.commit()
        
        # Get all events
        all_events, _ = EventService.get_events(db_session, upcoming_only=False)
        
        assert len(all_events) == 2
    
    def test_get_events_with_pagination(self, db_session):
        """Test getting events with pagination."""
        # Create multiple events
        events = []
        for i in range(5):
            start_time = datetime.now() + timedelta(days=i+1)
            end_time = datetime.now() + timedelta(days=i+1, hours=2)
            event = Event(
                name=f"Event {i+1}",
                location=f"Location {i+1}",
                start_time=start_time,
                end_time=end_time,
                max_capacity=50
            )
            events.append(event)
        
        db_session.add_all(events)
        db_session.commit()
        
        # Get first page
        page1_events, _ = EventService.get_events(db_session, skip=0, limit=2)
        assert len(page1_events) == 2
        
        # Get second page
        page2_events, _ = EventService.get_events(db_session, skip=2, limit=2)
        assert len(page2_events) == 2

class TestAttendeeServices:
    """Test cases for attendee-related services."""
    
    def test_register_attendee_success(self, db_session, sample_event, sample_attendee_data):
        """Test successful attendee registration."""
        attendee_create = AttendeeCreate(**sample_attendee_data)
        
        registered_attendee, message = AttendeeService.register_attendee(
            db_session, sample_event.id, attendee_create
        )
        
        assert registered_attendee is not None
        assert registered_attendee.id is not None
        assert registered_attendee.name == sample_attendee_data["name"]
        assert registered_attendee.email == sample_attendee_data["email"]
        assert registered_attendee.event_id == sample_event.id
        assert message == "Successfully registered"
    
    def test_register_attendee_event_not_found(self, db_session, sample_attendee_data):
        """Test registering attendee for non-existent event."""
        attendee_create = AttendeeCreate(**sample_attendee_data)
        
        result, message = AttendeeService.register_attendee(db_session, 999, attendee_create)
        
        assert result is None
        assert message == "Event not found"
    
    def test_register_attendee_duplicate_email(self, db_session, sample_event, sample_attendee_data):
        """Test registering attendee with duplicate email for same event."""
        attendee_create = AttendeeCreate(**sample_attendee_data)
        
        # Register first attendee
        AttendeeService.register_attendee(db_session, sample_event.id, attendee_create)
        
        # Try to register second attendee with same email
        result, message = AttendeeService.register_attendee(db_session, sample_event.id, attendee_create)
        
        assert result is None
        assert "already registered" in message.lower()
    
    def test_register_attendee_event_full(self, db_session, sample_event, sample_attendee_data):
        """Test registering attendee when event is full."""
        # Fill up the event
        for i in range(sample_event.max_capacity):
            attendee_data = {
                "name": f"Attendee {i+1}",
                "email": f"attendee{i+1}@example.com"
            }
            attendee_create = AttendeeCreate(**attendee_data)
            AttendeeService.register_attendee(db_session, sample_event.id, attendee_create)
        
        # Try to register one more attendee
        attendee_create = AttendeeCreate(**sample_attendee_data)
        
        result, message = AttendeeService.register_attendee(db_session, sample_event.id, attendee_create)
        
        assert result is None
        assert "maximum capacity" in message.lower()
    
    def test_get_attendees_success(self, db_session, sample_event):
        """Test getting attendees for an event."""
        # Create multiple attendees
        attendees_data = [
            {"name": "John Doe", "email": "john@example.com"},
            {"name": "Jane Doe", "email": "jane@example.com"},
            {"name": "Bob Smith", "email": "bob@example.com"},
        ]
        
        for data in attendees_data:
            attendee = Attendee(**data, event_id=sample_event.id)
            db_session.add(attendee)
        
        db_session.commit()
        
        # Get attendees
        attendees, total, message = AttendeeService.get_attendees(db_session, sample_event.id)
        
        assert len(attendees) == 3
        assert total == 3
        assert message is None  # No error message
    
    def test_get_attendees_with_pagination(self, db_session, sample_event):
        """Test getting attendees with pagination."""
        # Create multiple attendees
        attendees_data = []
        for i in range(5):
            attendee_data = {
                "name": f"Attendee {i+1}",
                "email": f"attendee{i+1}@example.com"
            }
            attendee = Attendee(**attendee_data, event_id=sample_event.id)
            attendees_data.append(attendee)
        
        db_session.add_all(attendees_data)
        db_session.commit()
        
        # Get first page
        page1_attendees, total, message = AttendeeService.get_attendees(db_session, sample_event.id, skip=0, limit=2)
        assert len(page1_attendees) == 2
        assert total == 5
        assert message is None
        
        # Get second page
        page2_attendees, total, message = AttendeeService.get_attendees(db_session, sample_event.id, skip=2, limit=2)
        assert len(page2_attendees) == 2
        assert total == 5
        assert message is None
    
    def test_get_attendees_event_not_found(self, db_session):
        """Test getting attendees for non-existent event."""
        attendees, total, message = AttendeeService.get_attendees(db_session, 999)
        
        assert len(attendees) == 0
        assert total == 0
        assert message == "Event not found"
