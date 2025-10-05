'use client';

import { useState, useEffect } from 'react';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { Event, Attendee } from '@/types';
import { apiClient } from '@/lib/api';
import { useTimezone } from '@/contexts/TimezoneContext';
import { toast } from 'sonner';
import { ChevronLeft, ChevronRight, Mail, Calendar, Trash2 } from 'lucide-react';

interface EventAttendeesDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  event: Event;
}

export function EventAttendeesDialog({ open, onOpenChange, event }: EventAttendeesDialogProps) {
  const { formatDateTime } = useTimezone();
  const [attendees, setAttendees] = useState<Attendee[]>([]);
  const [loading, setLoading] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalAttendees, setTotalAttendees] = useState(0);
  const perPage = 10;

  const fetchAttendees = async (page: number = 1) => {
    try {
      setLoading(true);
      const response = await apiClient.getEventAttendees(event.id, page, perPage);
      setAttendees(response.attendees);
      setTotalPages(response.total_pages);
      setTotalAttendees(response.total);
    } catch (error) {
      toast.error('Failed to fetch attendees');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (open) {
      fetchAttendees(currentPage);
    }
  }, [open, currentPage, event.id]);

  const handleDeleteAttendee = async (attendeeId: number) => {
    if (!confirm('Are you sure you want to remove this attendee?')) {
      return;
    }

    try {
      await apiClient.unregisterAttendee(event.id, attendeeId);
      toast.success('Attendee removed successfully');
      fetchAttendees(currentPage);
    } catch (error) {
      toast.error('Failed to remove attendee');
    }
  };


  const handlePageChange = (newPage: number) => {
    setCurrentPage(newPage);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[600px] max-h-[80vh] overflow-hidden flex flex-col">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            Attendees for {event.name}
            <Badge variant="secondary">{totalAttendees} total</Badge>
          </DialogTitle>
          <DialogDescription>
            Manage attendees for this event
          </DialogDescription>
        </DialogHeader>

        <div className="flex-1 overflow-hidden flex flex-col">
          {loading ? (
            <div className="flex items-center justify-center h-32">
              <div className="text-center">
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-gray-900 mx-auto"></div>
                <p className="mt-2 text-sm text-gray-600">Loading attendees...</p>
              </div>
            </div>
          ) : attendees.length === 0 ? (
            <div className="flex items-center justify-center h-32">
              <p className="text-gray-500">No attendees registered yet.</p>
            </div>
          ) : (
            <>
              <div className="flex-1 overflow-y-auto space-y-3 pr-2">
                {attendees.map((attendee) => (
                  <div key={attendee.id} className="border rounded-lg p-4">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h4 className="font-medium bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">{attendee.name}</h4>
                        <div className="flex items-center text-sm text-gray-600 mt-1">
                          <Mail className="h-4 w-4 mr-1" />
                          {attendee.email}
                        </div>
                        <div className="flex items-center text-sm text-gray-600 mt-1">
                          <Calendar className="h-4 w-4 mr-1" />
                          Registered: {formatDateTime(attendee.created_at)}
                        </div>
                      </div>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleDeleteAttendee(attendee.id)}
                        className="text-red-600 hover:text-red-700"
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>

              {totalPages > 1 && (
                <>
                  <Separator className="my-4" />
                  <div className="flex items-center justify-between">
                    <div className="text-sm text-gray-600">
                      Page {currentPage} of {totalPages}
                    </div>
                    <div className="flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handlePageChange(currentPage - 1)}
                        disabled={currentPage === 1 || loading}
                      >
                        <ChevronLeft className="h-4 w-4" />
                        Previous
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handlePageChange(currentPage + 1)}
                        disabled={currentPage === totalPages || loading}
                      >
                        Next
                        <ChevronRight className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </>
              )}
            </>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}