import pytest
from datetime import datetime, timedelta
import pytz
from sqlalchemy.exc import IntegrityError
from app.models import Event, Attendee

class TestEventModel:
    """Test cases for Event model."""
    
    def test_create_event(self, db_session):
        """Test creating an event with valid data."""
        # Use naive datetime for SQLite compatibility
        start_time = datetime.now() + timedelta(days=1)
        end_time = datetime.now() + timedelta(days=1, hours=2)
        
        event = Event(
            name="Test Event",
            location="Test Location",
            start_time=start_time,
            end_time=end_time,
            max_capacity=50
        )
        
        db_session.add(event)
        db_session.commit()
        db_session.refresh(event)
        
        assert event.id is not None
        assert event.name == "Test Event"
        assert event.location == "Test Location"
        assert event.max_capacity == 50
        assert event.created_at is not None
        assert event.updated_at is not None
    
    def test_event_requires_name(self, db_session):
        """Test that event requires a name."""
        start_time = datetime.now() + timedelta(days=1)
        end_time = datetime.now() + timedelta(days=1, hours=2)
        
        event = Event(
            name=None,
            location="Test Location",
            start_time=start_time,
            end_time=end_time,
            max_capacity=50
        )
        
        db_session.add(event)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_event_requires_location(self, db_session):
        """Test that event requires a location."""
        start_time = datetime.now() + timedelta(days=1)
        end_time = datetime.now() + timedelta(days=1, hours=2)
        
        event = Event(
            name="Test Event",
            location=None,
            start_time=start_time,
            end_time=end_time,
            max_capacity=50
        )
        
        db_session.add(event)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_event_requires_start_time(self, db_session):
        """Test that event requires a start time."""
        end_time = datetime.now() + timedelta(days=1, hours=2)
        
        event = Event(
            name="Test Event",
            location="Test Location",
            start_time=None,
            end_time=end_time,
            max_capacity=50
        )
        
        db_session.add(event)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_event_requires_end_time(self, db_session):
        """Test that event requires an end time."""
        start_time = datetime.now() + timedelta(days=1)
        
        event = Event(
            name="Test Event",
            location="Test Location",
            start_time=start_time,
            end_time=None,
            max_capacity=50
        )
        
        db_session.add(event)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_event_requires_max_capacity(self, db_session):
        """Test that event requires max capacity."""
        start_time = datetime.now() + timedelta(days=1)
        end_time = datetime.now() + timedelta(days=1, hours=2)
        
        event = Event(
            name="Test Event",
            location="Test Location",
            start_time=start_time,
            end_time=end_time,
            max_capacity=None
        )
        
        db_session.add(event)
        
        with pytest.raises(IntegrityError):
            db_session.commit()

class TestAttendeeModel:
    """Test cases for Attendee model."""
    
    def test_create_attendee(self, db_session, sample_event):
        """Test creating an attendee with valid data."""
        attendee = Attendee(
            name="John Doe",
            email="john.doe@example.com",
            event_id=sample_event.id
        )
        
        db_session.add(attendee)
        db_session.commit()
        db_session.refresh(attendee)
        
        assert attendee.id is not None
        assert attendee.name == "John Doe"
        assert attendee.email == "john.doe@example.com"
        assert attendee.event_id == sample_event.id
        assert attendee.created_at is not None
    
    def test_attendee_requires_name(self, db_session, sample_event):
        """Test that attendee requires a name."""
        attendee = Attendee(
            name=None,
            email="john.doe@example.com",
            event_id=sample_event.id
        )
        
        db_session.add(attendee)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_attendee_requires_email(self, db_session, sample_event):
        """Test that attendee requires an email."""
        attendee = Attendee(
            name="John Doe",
            email=None,
            event_id=sample_event.id
        )
        
        db_session.add(attendee)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_attendee_requires_event_id(self, db_session):
        """Test that attendee requires an event_id."""
        attendee = Attendee(
            name="John Doe",
            email="john.doe@example.com",
            event_id=None
        )
        
        db_session.add(attendee)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_attendee_email_allows_duplicates_per_event(self, db_session, sample_event):
        """Test that email duplicates are allowed at model level (business logic handled in services)."""
        attendee1 = Attendee(
            name="John Doe",
            email="john.doe@example.com",
            event_id=sample_event.id
        )
        attendee2 = Attendee(
            name="Jane Doe",
            email="john.doe@example.com",
            event_id=sample_event.id
        )
        
        db_session.add(attendee1)
        db_session.commit()
        
        db_session.add(attendee2)
        db_session.commit()  # This should succeed at model level
        
        # Both attendees should be saved
        attendees = db_session.query(Attendee).filter_by(event_id=sample_event.id).all()
        assert len(attendees) == 2
        assert attendees[0].email == attendees[1].email
    
    def test_attendee_relationship_with_event(self, db_session, sample_event):
        """Test the relationship between attendee and event."""
        attendee = Attendee(
            name="John Doe",
            email="john.doe@example.com",
            event_id=sample_event.id
        )
        
        db_session.add(attendee)
        db_session.commit()
        db_session.refresh(attendee)
        
        assert attendee.event == sample_event
        assert attendee in sample_event.attendees

class TestEventAttendeeRelationship:
    """Test cases for Event-Attendee relationships."""
    
    def test_event_attendees_relationship(self, db_session, sample_event):
        """Test that event can have multiple attendees."""
        attendee1 = Attendee(
            name="John Doe",
            email="john.doe@example.com",
            event_id=sample_event.id
        )
        attendee2 = Attendee(
            name="Jane Doe",
            email="jane.doe@example.com",
            event_id=sample_event.id
        )
        
        db_session.add_all([attendee1, attendee2])
        db_session.commit()
        
        assert len(sample_event.attendees) == 2
        assert attendee1 in sample_event.attendees
        assert attendee2 in sample_event.attendees
    
    def test_cascade_delete_event_removes_attendees(self, db_session, sample_event):
        """Test that deleting an event removes its attendees."""
        attendee = Attendee(
            name="John Doe",
            email="john.doe@example.com",
            event_id=sample_event.id
        )
        
        db_session.add(attendee)
        db_session.commit()
        
        # Delete the event
        db_session.delete(sample_event)
        db_session.commit()
        
        # Check that attendee is also deleted
        remaining_attendee = db_session.query(Attendee).filter_by(id=attendee.id).first()
        assert remaining_attendee is None
