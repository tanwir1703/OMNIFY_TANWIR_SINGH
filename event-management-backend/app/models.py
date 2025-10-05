from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import pytz
from datetime import datetime


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    location = Column(String(500), nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    max_capacity = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationship with attendees
    attendees = relationship("Attendee", back_populates="event", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Event(id={self.id}, name='{self.name}', location='{self.location}')>"

    @property
    def current_attendee_count(self):
        return len(self.attendees)

    @property
    def is_full(self):
        return self.current_attendee_count >= self.max_capacity

    @property
    def is_upcoming(self):
        now = datetime.now(pytz.timezone('Asia/Kolkata'))
        # Handle timezone-naive datetimes from SQLite
        start_time = self.start_time
        if start_time.tzinfo is None:
            # If naive, assume it's in IST
            start_time = pytz.timezone('Asia/Kolkata').localize(start_time)
        return start_time > now


class Attendee(Base):
    __tablename__ = "attendees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship with event
    event = relationship("Event", back_populates="attendees")

    def __repr__(self):
        return f"<Attendee(id={self.id}, name='{self.name}', email='{self.email}')>"
