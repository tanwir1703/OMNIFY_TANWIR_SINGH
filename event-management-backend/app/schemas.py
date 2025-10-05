from pydantic import BaseModel, EmailStr, validator
from typing import List, Optional
from datetime import datetime
import pytz


class EventBase(BaseModel):
    name: str
    location: str
    start_time: datetime
    end_time: datetime
    max_capacity: int

    @validator('name')
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()

    @validator('location')
    def validate_location(cls, v):
        if not v.strip():
            raise ValueError('Location cannot be empty')
        return v.strip()

    @validator('start_time', 'end_time')
    def validate_datetime(cls, v):
        if isinstance(v, str):
            # Parse ISO format datetime string
            try:
                v = datetime.fromisoformat(v.replace('Z', '+00:00'))
            except ValueError:
                raise ValueError('Invalid datetime format')
        
        # Ensure timezone awareness
        if v.tzinfo is None:
            # Assume IST if no timezone provided
            v = pytz.timezone('Asia/Kolkata').localize(v)
        
        return v

    @validator('end_time')
    def validate_end_after_start(cls, v, values):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('End time must be after start time')
        return v

    @validator('max_capacity')
    def validate_capacity(cls, v):
        if v <= 0:
            raise ValueError('Max capacity must be greater than 0')
        return v


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    max_capacity: Optional[int] = None

    @validator('start_time', 'end_time')
    def validate_datetime(cls, v):
        if v is not None:
            if isinstance(v, str):
                try:
                    v = datetime.fromisoformat(v.replace('Z', '+00:00'))
                except ValueError:
                    raise ValueError('Invalid datetime format')
            
            if v.tzinfo is None:
                v = pytz.timezone('Asia/Kolkata').localize(v)
        
        return v


class EventResponse(EventBase):
    id: int
    created_at: datetime
    updated_at: datetime
    current_attendee_count: int
    is_full: bool
    is_upcoming: bool

    class Config:
        from_attributes = True


class AttendeeBase(BaseModel):
    name: str
    email: EmailStr

    @validator('name')
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()


class AttendeeCreate(AttendeeBase):
    pass


class AttendeeResponse(AttendeeBase):
    id: int
    event_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AttendeeListResponse(BaseModel):
    attendees: List[AttendeeResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


class EventListResponse(BaseModel):
    events: List[EventResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None


class SuccessResponse(BaseModel):
    message: str
    data: Optional[dict] = None
