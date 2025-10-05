'use client';

import { useState, useEffect } from 'react';
import { Event } from '@/types';
import { apiClient } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Calendar, MapPin, Users, Clock, Trash2, Globe } from 'lucide-react';
import { CreateEventDialog } from '@/components/create-event-dialog';
import { EventAttendeesDialog } from '@/components/event-attendees-dialog';
import { RegisterAttendeeDialog } from '@/components/register-attendee-dialog';
import { useTimezone } from '@/contexts/TimezoneContext';
import { toast } from 'sonner';

export default function HomePage() {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState('upcoming');
  const [selectedEvent, setSelectedEvent] = useState<Event | null>(null);
  const [showCreateDialog, setShowCreateDialog] = useState(false);
  const [showAttendeesDialog, setShowAttendeesDialog] = useState(false);
  const [showRegisterDialog, setShowRegisterDialog] = useState(false);
  
  const { selectedTimezone, setSelectedTimezone, timezones, formatDateTime } = useTimezone();

  const fetchEvents = async (upcomingOnly: boolean = true) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiClient.getEvents(1, 100, upcomingOnly);
      setEvents(response.events);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch events');
      toast.error('Failed to fetch events');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvents(activeTab === 'upcoming');
  }, [activeTab]);

  const handleEventCreated = () => {
    fetchEvents(activeTab === 'upcoming');
    setShowCreateDialog(false);
    toast.success('Event created successfully!');
  };

  const handleAttendeeRegistered = () => {
    fetchEvents(activeTab === 'upcoming');
    setShowRegisterDialog(false);
    toast.success('Successfully registered for event!');
  };

  const handleDeleteEvent = async (eventId: number) => {
    try {
      await apiClient.deleteEvent(eventId);
      fetchEvents(activeTab === 'upcoming');
      toast.success('Event deleted successfully!');
    } catch (err) {
      toast.error('Failed to delete event');
    }
  };


  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
        <div className="container mx-auto px-4 py-8">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-4 border-blue-200 border-t-blue-600 mx-auto"></div>
              <p className="mt-4 text-gray-600 text-lg font-medium">Loading events...</p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      <div className="container mx-auto px-4 py-8">
        {/* Timezone Selector */}
        <div className="mb-6">
          <div className="flex items-center gap-3">
            <Globe className="h-5 w-5 text-blue-600" />
            <label className="text-sm font-medium text-gray-700">Timezone:</label>
            <Select value={selectedTimezone} onValueChange={setSelectedTimezone}>
              <SelectTrigger className="w-64 bg-white/80 backdrop-blur-sm text-gray-700">
                <SelectValue placeholder="Select timezone" className="text-gray-700" />
              </SelectTrigger>
              <SelectContent>
                {timezones.map((tz) => (
                  <SelectItem key={tz.value} value={tz.value}>
                    {tz.label} {tz.offset}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4">
          <div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
              Event Management System
            </h1>
            <p className="text-gray-600 mt-2 text-lg">Manage events and attendees with ease</p>
          </div>
          <Button 
            onClick={() => setShowCreateDialog(true)}
            className="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 shadow-lg hover:shadow-xl transition-all duration-300"
            size="lg"
          >
            <Calendar className="mr-2 h-5 w-5" />
            Create New Event
          </Button>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6 shadow-sm">
            <p className="text-red-800 font-medium">{error}</p>
          </div>
        )}

        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-2 bg-white/80 backdrop-blur-sm shadow-lg">
            <TabsTrigger value="upcoming" className="data-[state=active]:bg-blue-600 data-[state=active]:text-white">
              Upcoming Events
            </TabsTrigger>
            <TabsTrigger value="all" className="data-[state=active]:bg-blue-600 data-[state=active]:text-white">
              All Events
            </TabsTrigger>
          </TabsList>

          <TabsContent value={activeTab} className="mt-6">
            {events.length === 0 ? (
              <Card className="bg-white/80 backdrop-blur-sm shadow-lg">
                <CardContent className="flex flex-col items-center justify-center h-48 text-center">
                  <Calendar className="h-12 w-12 text-gray-400 mb-4" />
                  <h3 className="text-lg font-semibold text-gray-700 mb-2">No events found</h3>
                  <p className="text-gray-500">Create your first event to get started!</p>
                </CardContent>
              </Card>
            ) : (
              <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                {events.map((event, index) => (
                  <Card 
                    key={event.id} 
                    className="bg-white/80 backdrop-blur-sm hover:shadow-2xl hover:scale-105 transition-all duration-300 border-0 shadow-lg group"
                    style={{ animationDelay: `${index * 100}ms` }}
                  >
                    <CardHeader className="pb-4">
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <CardTitle className="text-xl font-bold text-gray-900 group-hover:text-blue-600 transition-colors">
                            {event.name}
                          </CardTitle>
                          <CardDescription className="mt-2">
                            <div className="flex items-center text-sm text-gray-600">
                              <MapPin className="h-4 w-4 mr-2 text-blue-500" />
                              {event.location}
                            </div>
                          </CardDescription>
                        </div>
                        <div className="flex flex-col gap-2">
                          {event.is_full && (
                            <Badge variant="destructive" className="animate-pulse">Full</Badge>
                          )}
                          {event.is_upcoming && (
                            <Badge className="bg-green-500 hover:bg-green-600">Upcoming</Badge>
                          )}
                        </div>
                      </div>
                    </CardHeader>
                    <CardContent className="pt-0">
                      <div className="space-y-4">
                        <div className="space-y-3">
                          <div className="flex items-center text-sm text-gray-600 bg-blue-50 rounded-lg p-3">
                            <Calendar className="h-4 w-4 mr-3 text-blue-600" />
                            <div>
                              <div className="font-medium text-gray-900">Start Time</div>
                              <div className="text-gray-600">{formatDateTime(event.start_time)}</div>
                            </div>
                          </div>
                          <div className="flex items-center text-sm text-gray-600 bg-green-50 rounded-lg p-3">
                            <Clock className="h-4 w-4 mr-3 text-green-600" />
                            <div>
                              <div className="font-medium text-gray-900">End Time</div>
                              <div className="text-gray-600">{formatDateTime(event.end_time)}</div>
                            </div>
                          </div>
                          <div className="flex items-center text-sm text-gray-600 bg-purple-50 rounded-lg p-3">
                            <Users className="h-4 w-4 mr-3 text-purple-600" />
                            <div className="flex-1">
                              <div className="font-medium text-gray-900">Attendance</div>
                              <div className="text-gray-600">
                                {event.current_attendee_count} / {event.max_capacity} attendees
                              </div>
                              <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                                <div 
                                  className="bg-gradient-to-r from-blue-500 to-purple-500 h-2 rounded-full transition-all duration-300"
                                  style={{ width: `${(event.current_attendee_count / event.max_capacity) * 100}%` }}
                                ></div>
                              </div>
                            </div>
                          </div>
                        </div>
                        
                        <div className="flex flex-wrap gap-2 pt-4 border-t border-gray-100">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => {
                              setSelectedEvent(event);
                              setShowAttendeesDialog(true);
                            }}
                            className="flex-1 bg-white hover:bg-blue-50 hover:border-blue-300 transition-colors text-black hover:text-black"
                          >
                            <Users className="h-4 w-4 mr-2" />
                            View Attendees
                          </Button>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => {
                              setSelectedEvent(event);
                              setShowRegisterDialog(true);
                            }}
                            disabled={event.is_full || !event.is_upcoming}
                            className="flex-1 bg-white hover:bg-green-50 hover:border-green-300 transition-colors disabled:opacity-50 text-black hover:text-black"
                          >
                            <Calendar className="h-4 w-4 mr-2" />
                            Register
                          </Button>
                          <Button
                            variant="destructive"
                            size="sm"
                            onClick={() => handleDeleteEvent(event.id)}
                            className="bg-red-500 hover:bg-red-600 transition-colors"
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                </Card>
              ))}
            </div>
          )}
          </TabsContent>
        </Tabs>

        {/* Dialogs */}
        <CreateEventDialog
          open={showCreateDialog}
          onOpenChange={setShowCreateDialog}
          onEventCreated={handleEventCreated}
        />

        {selectedEvent && (
          <>
            <EventAttendeesDialog
              open={showAttendeesDialog}
              onOpenChange={setShowAttendeesDialog}
              event={selectedEvent}
            />

            <RegisterAttendeeDialog
              open={showRegisterDialog}
              onOpenChange={setShowRegisterDialog}
              event={selectedEvent}
              onAttendeeRegistered={handleAttendeeRegistered}
            />
          </>
        )}
      </div>
    </div>
  );
}