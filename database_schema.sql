-- Event Management System Database Schema
-- PostgreSQL Database Schema

-- Create database (run this separately)
-- CREATE DATABASE event_management;

-- Use the database
-- \c event_management;

-- Events table
CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    location VARCHAR(500) NOT NULL,
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE NOT NULL,
    max_capacity INTEGER NOT NULL CHECK (max_capacity > 0),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for events table
CREATE INDEX IF NOT EXISTS ix_events_id ON events (id);
CREATE INDEX IF NOT EXISTS ix_events_name ON events (name);
CREATE INDEX IF NOT EXISTS ix_events_start_time ON events (start_time);

-- Attendees table
CREATE TABLE IF NOT EXISTS attendees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    event_id INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Foreign key constraint
    CONSTRAINT fk_attendees_event_id 
        FOREIGN KEY (event_id) 
        REFERENCES events(id) 
        ON DELETE CASCADE
);

-- Indexes for attendees table
CREATE INDEX IF NOT EXISTS ix_attendees_id ON attendees (id);
CREATE INDEX IF NOT EXISTS ix_attendees_email ON attendees (email);
CREATE INDEX IF NOT EXISTS ix_attendees_event_id ON attendees (event_id);

-- Unique constraint to prevent duplicate email registrations per event
-- Note: This constraint is enforced at the application level in the services
-- Uncomment the line below if you want database-level enforcement
-- CREATE UNIQUE INDEX IF NOT EXISTS ix_attendees_event_email_unique ON attendees (event_id, email);

-- Sample data (optional)
INSERT INTO events (name, location, start_time, end_time, max_capacity) VALUES
('Tech Conference 2024', 'Convention Center, San Francisco', '2024-12-15 09:00:00+00', '2024-12-15 17:00:00+00', 500),
('AI Workshop', 'Tech Hub, New York', '2024-12-20 10:00:00+00', '2024-12-20 16:00:00+00', 100),
('DevOps Meetup', 'Community Center, Seattle', '2024-12-25 14:00:00+00', '2024-12-25 18:00:00+00', 50)
ON CONFLICT DO NOTHING;

-- Sample attendees (optional)
INSERT INTO attendees (name, email, event_id) VALUES
('John Doe', 'john.doe@example.com', 1),
('Jane Smith', 'jane.smith@example.com', 1),
('Bob Johnson', 'bob.johnson@example.com', 2),
('Alice Brown', 'alice.brown@example.com', 1)
ON CONFLICT DO NOTHING;

-- Views for common queries

-- View for events with attendee count
CREATE OR REPLACE VIEW events_with_stats AS
SELECT 
    e.*,
    COUNT(a.id) as current_attendee_count,
    CASE 
        WHEN COUNT(a.id) >= e.max_capacity THEN true 
        ELSE false 
    END as is_full,
    CASE 
        WHEN e.start_time > NOW() THEN true 
        ELSE false 
    END as is_upcoming
FROM events e
LEFT JOIN attendees a ON e.id = a.event_id
GROUP BY e.id, e.name, e.location, e.start_time, e.end_time, e.max_capacity, e.created_at, e.updated_at;

-- View for attendee details with event information
CREATE OR REPLACE VIEW attendees_with_events AS
SELECT 
    a.id,
    a.name,
    a.email,
    a.event_id,
    a.created_at as registered_at,
    e.name as event_name,
    e.location as event_location,
    e.start_time as event_start_time,
    e.end_time as event_end_time
FROM attendees a
JOIN events e ON a.event_id = e.id;

-- Useful queries

-- Get all upcoming events
-- SELECT * FROM events WHERE start_time > NOW() ORDER BY start_time;

-- Get events with available spots
-- SELECT * FROM events_with_stats WHERE NOT is_full AND is_upcoming;

-- Get attendee count for a specific event
-- SELECT event_id, COUNT(*) as attendee_count FROM attendees GROUP BY event_id;

-- Get events with their attendee counts
-- SELECT * FROM events_with_stats ORDER BY start_time;
