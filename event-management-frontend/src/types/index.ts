export interface Event {
  id: number;
  name: string;
  location: string;
  start_time: string;
  end_time: string;
  max_capacity: number;
  created_at: string;
  updated_at: string;
  current_attendee_count: number;
  is_full: boolean;
  is_upcoming: boolean;
}

export interface Attendee {
  id: number;
  name: string;
  email: string;
  event_id: number;
  created_at: string;
}

export interface EventCreate {
  name: string;
  location: string;
  start_time: string;
  end_time: string;
  max_capacity: number;
}

export interface AttendeeCreate {
  name: string;
  email: string;
}

export interface EventListResponse {
  events: Event[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

export interface AttendeeListResponse {
  attendees: Attendee[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

export interface ApiError {
  detail: string;
  error_code?: string;
}

export interface SuccessResponse {
  message: string;
  data?: any;
}
