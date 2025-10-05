'use client';

import React, { createContext, useContext, useState, ReactNode } from 'react';
import { toast } from 'sonner';

interface TimezoneContextType {
  selectedTimezone: string;
  setSelectedTimezone: (timezone: string) => void;
  timezones: Array<{ value: string; label: string; offset: string }>;
  formatDateTime: (dateTime: string) => string;
}

const TimezoneContext = createContext<TimezoneContextType | undefined>(undefined);

const timezones = [
  { value: 'Asia/Kolkata', label: 'Asia/Kolkata (IST)', offset: '+05:30' },
  { value: 'America/New_York', label: 'America/New_York (EST)', offset: '-05:00' },
  { value: 'America/Los_Angeles', label: 'America/Los_Angeles (PST)', offset: '-08:00' },
  { value: 'Europe/London', label: 'Europe/London (GMT)', offset: '+00:00' },
  { value: 'Europe/Paris', label: 'Europe/Paris (CET)', offset: '+01:00' },
  { value: 'Asia/Tokyo', label: 'Asia/Tokyo (JST)', offset: '+09:00' },
  { value: 'Australia/Sydney', label: 'Australia/Sydney (AEST)', offset: '+10:00' },
  { value: 'Asia/Shanghai', label: 'Asia/Shanghai (CST)', offset: '+08:00' },
];

interface TimezoneProviderProps {
  children: ReactNode;
}

export function TimezoneProvider({ children }: TimezoneProviderProps) {
  const [selectedTimezone, setSelectedTimezone] = useState('Asia/Kolkata');

  const handleTimezoneChange = (timezone: string) => {
    setSelectedTimezone(timezone);
    toast.success(`Timezone changed to ${timezone}`);
  };

  const formatDateTime = (dateTime: string) => {
    return new Date(dateTime).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      timeZone: selectedTimezone,
      timeZoneName: 'short',
    });
  };

  const value: TimezoneContextType = {
    selectedTimezone,
    setSelectedTimezone: handleTimezoneChange,
    timezones,
    formatDateTime,
  };

  return (
    <TimezoneContext.Provider value={value}>
      {children}
    </TimezoneContext.Provider>
  );
}

export function useTimezone() {
  const context = useContext(TimezoneContext);
  if (context === undefined) {
    throw new Error('useTimezone must be used within a TimezoneProvider');
  }
  return context;
}
