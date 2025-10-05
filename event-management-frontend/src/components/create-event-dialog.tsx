'use client';

import { useState } from 'react';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { apiClient } from '@/lib/api';
import { EventCreate } from '@/types';
import { useTimezone } from '@/contexts/TimezoneContext';
import { toast } from 'sonner';

interface CreateEventDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onEventCreated: () => void;
}

export function CreateEventDialog({ open, onOpenChange, onEventCreated }: CreateEventDialogProps) {
  const { selectedTimezone } = useTimezone();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState<EventCreate>({
    name: '',
    location: '',
    start_time: '',
    end_time: '',
    max_capacity: 0,
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.name || !formData.location || !formData.start_time || !formData.end_time || formData.max_capacity <= 0) {
      toast.error('Please fill in all fields correctly');
      return;
    }

    try {
      setLoading(true);
      await apiClient.createEvent(formData);
      onEventCreated();
      setFormData({
        name: '',
        location: '',
        start_time: '',
        end_time: '',
        max_capacity: 0,
      });
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Failed to create event');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (field: keyof EventCreate, value: string | number) => {
    setFormData(prev => ({
      ...prev,
      [field]: value,
    }));
  };

  // Convert datetime to local format for input
  const formatDateTimeForInput = (dateTime: string) => {
    if (!dateTime) return '';
    const date = new Date(dateTime);
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    return `${year}-${month}-${day}T${hours}:${minutes}`;
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[500px]  backdrop-blur-sm">
        <DialogHeader>
          <DialogTitle className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
            Create New Event
          </DialogTitle>
          <DialogDescription className="text-gray-600">
            Fill in the details to create a new event. Times will be in {selectedTimezone}.
          </DialogDescription>
        </DialogHeader>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="name">Event Name</Label>
            <Input
              id="name"
              value={formData.name}
              onChange={(e) => handleInputChange('name', e.target.value)}
              placeholder="Enter event name"
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="location">Location</Label>
            <Input
              id="location"
              value={formData.location}
              onChange={(e) => handleInputChange('location', e.target.value)}
              placeholder="Enter event location"
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="start_date">Start Date</Label>
              <Input
                id="start_date"
                type="date"
                value={formData.start_time ? formData.start_time.split('T')[0] : ''}
                onChange={(e) => {
                  const time = formData.start_time ? formData.start_time.split('T')[1] : '09:00';
                  handleInputChange('start_time', `${e.target.value}T${time}`);
                }}
                className="w-full"
                min={new Date().toISOString().split('T')[0]}
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="start_time">Start Time</Label>
              <Input
                id="start_time"
                type="time"
                value={formData.start_time ? formData.start_time.split('T')[1] : '09:00'}
                onChange={(e) => {
                  const date = formData.start_time ? formData.start_time.split('T')[0] : new Date().toISOString().split('T')[0];
                  handleInputChange('start_time', `${date}T${e.target.value}`);
                }}
                className="w-full"
                required
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="end_date">End Date</Label>
              <Input
                id="end_date"
                type="date"
                value={formData.end_time ? formData.end_time.split('T')[0] : ''}
                onChange={(e) => {
                  const time = formData.end_time ? formData.end_time.split('T')[1] : '17:00';
                  handleInputChange('end_time', `${e.target.value}T${time}`);
                }}
                className="w-full"
                min={formData.start_time ? formData.start_time.split('T')[0] : new Date().toISOString().split('T')[0]}
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="end_time">End Time</Label>
              <Input
                id="end_time"
                type="time"
                value={formData.end_time ? formData.end_time.split('T')[1] : '17:00'}
                onChange={(e) => {
                  const date = formData.end_time ? formData.end_time.split('T')[0] : new Date().toISOString().split('T')[0];
                  handleInputChange('end_time', `${date}T${e.target.value}`);
                }}
                className="w-full"
                required
              />
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="max_capacity">Maximum Capacity</Label>
            <Input
              id="max_capacity"
              type="number"
              min="1"
              value={formData.max_capacity}
              onChange={(e) => handleInputChange('max_capacity', parseInt(e.target.value) || 0)}
              placeholder="Enter maximum capacity"
              required
            />
          </div>

          <DialogFooter className="gap-3">
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
              disabled={loading}
              className="flex-1"
            >
              Cancel
            </Button>
            <Button 
              type="submit" 
              disabled={loading}
              className="flex-1 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700"
            >
              {loading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent mr-2"></div>
                  Creating...
                </>
              ) : (
                'Create Event'
              )}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}