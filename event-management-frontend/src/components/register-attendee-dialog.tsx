'use client';

import { useState } from 'react';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Event, AttendeeCreate } from '@/types';
import { apiClient } from '@/lib/api';
import { useTimezone } from '@/contexts/TimezoneContext';
import { toast } from 'sonner';

interface RegisterAttendeeDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  event: Event;
  onAttendeeRegistered: () => void;
}

export function RegisterAttendeeDialog({ 
  open, 
  onOpenChange, 
  event, 
  onAttendeeRegistered
}: RegisterAttendeeDialogProps) {
  const { selectedTimezone } = useTimezone();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState<AttendeeCreate>({
    name: '',
    email: '',
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.name || !formData.email) {
      toast.error('Please fill in all fields');
      return;
    }

    try {
      setLoading(true);
      await apiClient.registerAttendee(event.id, formData);
      onAttendeeRegistered();
      setFormData({
        name: '',
        email: '',
      });
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Failed to register attendee');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (field: keyof AttendeeCreate, value: string) => {
    setFormData(prev => ({
      ...prev,
      [field]: value,
    }));
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>Register for {event.name}</DialogTitle>
          <DialogDescription>
            Register as an attendee for this event.
          </DialogDescription>
        </DialogHeader>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="name">Full Name</Label>
            <Input
              id="name"
              value={formData.name}
              onChange={(e) => handleInputChange('name', e.target.value)}
              placeholder="Enter your full name"
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="email">Email Address</Label>
            <Input
              id="email"
              type="email"
              value={formData.email}
              onChange={(e) => handleInputChange('email', e.target.value)}
              placeholder="Enter your email address"
              required
            />
          </div>

          <div className="text-sm text-gray-600">
            <p><strong>Event:</strong> {event.name}</p>
            <p><strong>Location:</strong> {event.location}</p>
            <p><strong>Available Spots:</strong> {event.max_capacity - event.current_attendee_count} / {event.max_capacity}</p>
          </div>

          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
              disabled={loading}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={loading}>
              {loading ? 'Registering...' : 'Register'}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}