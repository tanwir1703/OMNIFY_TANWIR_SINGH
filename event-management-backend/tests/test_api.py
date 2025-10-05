import pytest
from datetime import datetime, timedelta
import pytz
from fastapi.testclient import TestClient
from app.main import app

class TestEventAPI:
    """Test cases for event API endpoints."""
    
    def test_create_event_success(self, client, sample_event_data):
        """Test successful event creation via API."""
        response = client.post("/api/v1/events/", json=sample_event_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_event_data["name"]
        assert data["location"] == sample_event_data["location"]
        assert data["max_capacity"] == sample_event_data["max_capacity"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_event_invalid_data(self, client):
        """Test event creation with invalid data."""
        invalid_data = {
            "name": "",  # Empty name
            "location": "Test Location",
            "start_time": "2024-12-25T10:00:00",
            "end_time": "2024-12-25T12:00:00",
            "max_capacity": 50
        }
        
        response = client.post("/api/v1/events/", json=invalid_data)
        assert response.status_code == 422
    
    def test_create_event_end_time_before_start_time(self, client):
        """Test event creation with end time before start time."""
        invalid_data = {
            "name": "Test Event",
            "location": "Test Location",
            "start_time": "2024-12-25T12:00:00",
            "end_time": "2024-12-25T10:00:00",  # End before start
            "max_capacity": 50
        }
        
        response = client.post("/api/v1/events/", json=invalid_data)
        assert response.status_code == 422
    
    def test_get_events_upcoming_only(self, client):
        """Test getting upcoming events only."""
        # Create past event
        past_start = datetime.now() - timedelta(days=1)
        past_end = datetime.now() - timedelta(hours=22)
        past_event_data = {
            "name": "Past Event",
            "location": "Past Location",
            "start_time": past_start.isoformat(),
            "end_time": past_end.isoformat(),
            "max_capacity": 50
        }
        
        # Create upcoming event
        future_start = datetime.now() + timedelta(days=1)
        future_end = datetime.now() + timedelta(days=1, hours=2)
        future_event_data = {
            "name": "Future Event",
            "location": "Future Location",
            "start_time": future_start.isoformat(),
            "end_time": future_end.isoformat(),
            "max_capacity": 50
        }
        
        # Create both events
        client.post("/api/v1/events/", json=past_event_data)
        client.post("/api/v1/events/", json=future_event_data)
        
        # Get upcoming events only
        response = client.get("/api/v1/events/?upcoming_only=true")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["events"]) == 1
        assert data["events"][0]["name"] == "Future Event"
    
    def test_get_events_all(self, client):
        """Test getting all events."""
        # Create past event
        past_start = datetime.now() - timedelta(days=1)
        past_end = datetime.now() - timedelta(hours=22)
        past_event_data = {
            "name": "Past Event",
            "location": "Past Location",
            "start_time": past_start.isoformat(),
            "end_time": past_end.isoformat(),
            "max_capacity": 50
        }
        
        # Create upcoming event
        future_start = datetime.now() + timedelta(days=1)
        future_end = datetime.now() + timedelta(days=1, hours=2)
        future_event_data = {
            "name": "Future Event",
            "location": "Future Location",
            "start_time": future_start.isoformat(),
            "end_time": future_end.isoformat(),
            "max_capacity": 50
        }
        
        # Create both events
        client.post("/api/v1/events/", json=past_event_data)
        client.post("/api/v1/events/", json=future_event_data)
        
        # Get all events
        response = client.get("/api/v1/events/?upcoming_only=false")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["events"]) == 2
    
    def test_get_events_with_pagination(self, client):
        """Test getting events with pagination."""
        # Create multiple events
        for i in range(5):
            start_time = datetime.now() + timedelta(days=i+1)
            end_time = datetime.now() + timedelta(days=i+1, hours=2)
            event_data = {
                "name": f"Event {i+1}",
                "location": f"Location {i+1}",
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "max_capacity": 50
            }
            client.post("/api/v1/events/", json=event_data)
        
        # Get first page
        response = client.get("/api/v1/events/?page=1&per_page=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["events"]) == 2
        assert data["page"] == 1
        assert data["per_page"] == 2
        assert data["total"] == 5
        assert data["total_pages"] == 3

class TestAttendeeAPI:
    """Test cases for attendee API endpoints."""
    
    def test_register_attendee_success(self, client, sample_event, sample_attendee_data):
        """Test successful attendee registration via API."""
        response = client.post(
            f"/api/v1/events/{sample_event.id}/register",
            json=sample_attendee_data
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_attendee_data["name"]
        assert data["email"] == sample_attendee_data["email"]
        assert data["event_id"] == sample_event.id
        assert "id" in data
        assert "created_at" in data
    
    def test_register_attendee_event_not_found(self, client, sample_attendee_data):
        """Test registering attendee for non-existent event."""
        response = client.post(
            "/api/v1/events/999/register",
            json=sample_attendee_data
        )
        
        assert response.status_code == 400
        assert "Event not found" in response.json()["detail"]
    
    def test_register_attendee_invalid_data(self, client, sample_event):
        """Test attendee registration with invalid data."""
        invalid_data = {
            "name": "",  # Empty name
            "email": "invalid-email"  # Invalid email format
        }
        
        response = client.post(
            f"/api/v1/events/{sample_event.id}/register",
            json=invalid_data
        )
        
        assert response.status_code == 422
    
    def test_register_attendee_duplicate_email(self, client, sample_event, sample_attendee_data):
        """Test registering attendee with duplicate email."""
        # Register first attendee
        client.post(
            f"/api/v1/events/{sample_event.id}/register",
            json=sample_attendee_data
        )
        
        # Try to register second attendee with same email
        response = client.post(
            f"/api/v1/events/{sample_event.id}/register",
            json=sample_attendee_data
        )
        
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()
    
    def test_register_attendee_event_full(self, client, sample_event):
        """Test registering attendee when event is full."""
        # Fill up the event
        for i in range(sample_event.max_capacity):
            attendee_data = {
                "name": f"Attendee {i+1}",
                "email": f"attendee{i+1}@example.com"
            }
            client.post(
                f"/api/v1/events/{sample_event.id}/register",
                json=attendee_data
            )
        
        # Try to register one more attendee
        attendee_data = {
            "name": "Extra Attendee",
            "email": "extra@example.com"
        }
        
        response = client.post(
            f"/api/v1/events/{sample_event.id}/register",
            json=attendee_data
        )
        
        assert response.status_code == 400
        assert "maximum capacity" in response.json()["detail"].lower()
    
    def test_get_attendees_success(self, client, sample_event):
        """Test getting attendees for an event."""
        # Create multiple attendees
        attendees_data = [
            {"name": "John Doe", "email": "john@example.com"},
            {"name": "Jane Doe", "email": "jane@example.com"},
            {"name": "Bob Smith", "email": "bob@example.com"},
        ]
        
        for data in attendees_data:
            client.post(f"/api/v1/events/{sample_event.id}/register", json=data)
        
        # Get attendees
        response = client.get(f"/api/v1/events/{sample_event.id}/attendees")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["attendees"]) == 3
    
    def test_get_attendees_with_pagination(self, client, sample_event):
        """Test getting attendees with pagination."""
        # Create multiple attendees
        for i in range(5):
            attendee_data = {
                "name": f"Attendee {i+1}",
                "email": f"attendee{i+1}@example.com"
            }
            client.post(f"/api/v1/events/{sample_event.id}/register", json=attendee_data)
        
        # Get first page
        response = client.get(f"/api/v1/events/{sample_event.id}/attendees?page=1&per_page=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["attendees"]) == 2
        assert data["page"] == 1
        assert data["per_page"] == 2
        assert data["total"] == 5
        assert data["total_pages"] == 3
    
    def test_get_attendees_event_not_found(self, client):
        """Test getting attendees for non-existent event."""
        response = client.get("/api/v1/events/999/attendees")
        
        assert response.status_code == 404
        assert "Event not found" in response.json()["detail"]

class TestRootEndpoint:
    """Test cases for root endpoint."""
    
    def test_root_endpoint(self, client):
        """Test the root endpoint."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data
        assert "redoc" in data
