# Event Management System

A full-stack event management system built with FastAPI (Python) backend and Next.js (React) frontend, featuring event creation, attendee registration, and comprehensive timezone support.

## 🏗️ Architecture

- **Backend**: FastAPI with Python 3.12+
- **Frontend**: Next.js 15 with TypeScript
- **Database**: PostgreSQL with SQLAlchemy ORM
- **UI Components**: Shadcn UI with Tailwind CSS
- **Timezone Support**: Global timezone management with React Context

## 📋 Prerequisites

- Python 3.12+
- Node.js 18+
- PostgreSQL 12+
- Git

## 🚀 Quick Start

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd event-management-system
   ```

2. **Set up Python virtual environment**
   ```bash
   cd event-management-backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**
   ```bash
   # Create database
   createdb event_management
   
   # Update database URL in app/config.py
   # Default: postgresql://tanwirsingh@localhost:5432/event_management
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start the backend server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd ../event-management-frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm run dev
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8002
   - API Documentation: http://localhost:8002/docs

## 📊 Database Schema

### Events Table
```sql
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    location VARCHAR(500) NOT NULL,
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE NOT NULL,
    max_capacity INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX ix_events_id ON events (id);
CREATE INDEX ix_events_name ON events (name);
```

### Attendees Table
```sql
CREATE TABLE attendees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    event_id INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (event_id) REFERENCES events(id)
);

CREATE INDEX ix_attendees_id ON attendees (id);
CREATE INDEX ix_attendees_email ON attendees (email);
```

## 🔌 API Endpoints

### Events

#### Create Event
```bash
curl -X POST "http://localhost:8002/api/v1/events/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Tech Conference 2024",
    "location": "Convention Center, San Francisco",
    "start_time": "2024-12-15T09:00:00",
    "end_time": "2024-12-15T17:00:00",
    "max_capacity": 500
  }'
```

#### Get Events
```bash
# Get all events
curl -X GET "http://localhost:8002/api/v1/events/?upcoming_only=false"

# Get upcoming events only
curl -X GET "http://localhost:8002/api/v1/events/?upcoming_only=true"

# Get events with pagination
curl -X GET "http://localhost:8002/api/v1/events/?page=1&per_page=10"
```

#### Update Event
```bash
curl -X PUT "http://localhost:8002/api/v1/events/1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Tech Conference 2024",
    "location": "Updated Convention Center",
    "start_time": "2024-12-15T10:00:00",
    "end_time": "2024-12-15T18:00:00",
    "max_capacity": 600
  }'
```

#### Delete Event
```bash
curl -X DELETE "http://localhost:8002/api/v1/events/1"
```

### Attendees

#### Register Attendee
```bash
curl -X POST "http://localhost:8002/api/v1/events/1/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john.doe@example.com"
  }'
```

#### Get Event Attendees
```bash
# Get all attendees for an event
curl -X GET "http://localhost:8002/api/v1/events/1/attendees"

# Get attendees with pagination
curl -X GET "http://localhost:8002/api/v1/events/1/attendees?page=1&per_page=10"
```

#### Delete Attendee
```bash
curl -X DELETE "http://localhost:8002/api/v1/events/1/attendees/1"
```

## 🧪 Testing

### Backend Tests
```bash
cd event-management-backend
source venv/bin/activate

# Run all tests
pytest tests/ -v

# Run specific test categories
pytest tests/test_models.py -v      # Model tests
pytest tests/test_services.py -v    # Service tests
pytest tests/test_api.py -v         # API tests

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Frontend Tests
```bash
cd event-management-frontend

# Run tests
npm test

# Run tests with coverage
npm run test:coverage
```

## 🎯 Key Features

### Backend Features
- ✅ **Event Management**: Create, read, update, delete events
- ✅ **Attendee Registration**: Register attendees with duplicate prevention
- ✅ **Capacity Management**: Prevent overbooking
- ✅ **Timezone Support**: IST timezone handling with proper datetime management
- ✅ **Pagination**: Efficient data retrieval with pagination
- ✅ **Input Validation**: Comprehensive data validation using Pydantic
- ✅ **Error Handling**: Detailed error responses and status codes
- ✅ **Database Migrations**: Alembic-based schema management
- ✅ **API Documentation**: Auto-generated OpenAPI/Swagger docs

### Frontend Features
- ✅ **Modern UI**: Beautiful, responsive design with Shadcn UI
- ✅ **Event Management**: Create and manage events with intuitive interface
- ✅ **Attendee Management**: Register and view attendees
- ✅ **Timezone Support**: Global timezone selector with real-time updates
- ✅ **Real-time Updates**: Live data synchronization
- ✅ **Form Validation**: Client-side validation with error handling
- ✅ **Responsive Design**: Mobile-first approach
- ✅ **Loading States**: Smooth user experience with loading indicators

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
DATABASE_URL="postgresql://username:password@localhost:5432/event_management"
SECRET_KEY="your-secret-key-here"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
TIMEZONE="Asia/Kolkata"
```

### Frontend Configuration

Update `src/lib/api.ts` if needed:
```typescript
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8002';
```

## 📝 Assumptions

1. **Timezone**: Events are created in IST (Asia/Kolkata) timezone by default
2. **Capacity**: Events have a maximum capacity limit that cannot be exceeded
3. **Email Uniqueness**: Each email can only register once per event
4. **Date Validation**: End time must be after start time
5. **Required Fields**: All event and attendee fields are required
6. **Database**: PostgreSQL is used as the primary database
7. **API Versioning**: API endpoints are versioned with `/api/v1/` prefix

## 🐛 Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Kill process on port 8002
   lsof -ti:8002 | xargs kill -9
   ```

2. **Database Connection Issues**
   - Ensure PostgreSQL is running
   - Check database credentials in `app/config.py`
   - Verify database exists

3. **Migration Issues**
   ```bash
   # Reset migrations
   alembic downgrade base
   alembic upgrade head
   ```

4. **Frontend Build Issues**
   ```bash
   # Clear cache and reinstall
   rm -rf node_modules package-lock.json
   npm install
   ```

## 📚 API Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8002/docs
- **ReDoc**: http://localhost:8002/redoc

## 🏗️ Project Structure

```
event-management-system/
├── event-management-backend/
│   ├── app/
│   │   ├── routers/          # API route handlers
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── services.py       # Business logic
│   │   ├── database.py       # Database configuration
│   │   └── main.py           # FastAPI application
│   ├── alembic/              # Database migrations
│   ├── tests/                # Test files
│   └── requirements.txt      # Python dependencies
├── event-management-frontend/
│   ├── src/
│   │   ├── app/              # Next.js app router
│   │   ├── components/       # React components
│   │   ├── lib/              # Utilities and API client
│   │   ├── types/            # TypeScript types
│   │   └── contexts/         # React contexts
│   └── package.json          # Node.js dependencies
└── README.md
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the API documentation at `/docs`
- Review the test files for usage examples
- Open an issue for bugs or feature requests