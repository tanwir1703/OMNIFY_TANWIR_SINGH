import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import get_db, Base
from app.models import Event, Attendee
from datetime import datetime, timedelta
import pytz

# Test database URL (using SQLite for testing)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

# Create test engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def client():
    """Create test client."""
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    """Create database session for testing."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def sample_event_data():
    """Sample event data for testing."""
    # Use naive datetime for SQLite compatibility
    start_time = datetime.now() + timedelta(days=1)
    end_time = datetime.now() + timedelta(days=1, hours=2)
    
    return {
        "name": "Test Event",
        "location": "Test Location",
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "max_capacity": 50
    }

@pytest.fixture
def sample_attendee_data():
    """Sample attendee data for testing."""
    return {
        "name": "John Doe",
        "email": "john.doe@example.com"
    }

@pytest.fixture
def sample_event(db_session, sample_event_data):
    """Create a sample event in the database."""
    # Convert string dates to datetime objects
    event_data = sample_event_data.copy()
    event_data['start_time'] = datetime.fromisoformat(event_data['start_time'])
    event_data['end_time'] = datetime.fromisoformat(event_data['end_time'])
    
    event = Event(**event_data)
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event

@pytest.fixture
def sample_attendee(db_session, sample_event, sample_attendee_data):
    """Create a sample attendee in the database."""
    attendee = Attendee(
        **sample_attendee_data,
        event_id=sample_event.id
    )
    db_session.add(attendee)
    db_session.commit()
    db_session.refresh(attendee)
    return attendee
