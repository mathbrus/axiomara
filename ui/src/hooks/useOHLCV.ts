'use client';

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getOHLCV, getAvailableOHLCV } from '../services/experiments';
import { OHLCVRequest } from '../types/api-types';

export const useOHLCV = () => {
  const [selectedExchange, setSelectedExchange] = useState<string>('');
  const [selectedPair, setSelectedPair] = useState<string>('');
  const [startTime, setStartTime] = useState<string>('');
  const [endTime, setEndTime] = useState<string>('');

  // Fetch available exchanges and pairs
  const {
    data: availability,
    isLoading: availabilityLoading,
    error: availabilityError,
  } = useQuery({
    queryKey: ['ohlcv-availability'],
    queryFn: getAvailableOHLCV,
  });

  // Fetch OHLCV data
  const {
    data: ohlcvData,
    isLoading: dataLoading,
    error: dataError,
    refetch: fetchOHLCV,
  } = useQuery({
    queryKey: ['ohlcv', selectedExchange, selectedPair, startTime, endTime],
    queryFn: () => {
      if (!selectedExchange || !selectedPair || !startTime || !endTime) {
        return Promise.resolve([]);
      }

      const request: OHLCVRequest = {
        exchange: selectedExchange,
        pair: selectedPair,
        start: new Date(startTime).getTime(),
        end: new Date(endTime).getTime(),
      };

      return getOHLCV(request);
    },
    enabled: false, // Don't auto-fetch, wait for user action
  });

  const availablePairs = selectedExchange
    ? availability?.pairs_by_exchange[selectedExchange] || []
    : [];

  const handleFetchData = () => {
    if (selectedExchange && selectedPair && startTime && endTime) {
      fetchOHLCV();
    }
  };

  const resetForm = () => {
    setSelectedExchange('');
    setSelectedPair('');
    setStartTime('');
    setEndTime('');
  };

  return {
    // State
    selectedExchange,
    selectedPair,
    startTime,
    endTime,
    ohlcvData,
    availability,
    availablePairs,

    // Loading states
    availabilityLoading,
    dataLoading,

    // Errors
    availabilityError: availabilityError?.message,
    dataError: dataError?.message,

    // Actions
    setSelectedExchange,
    setSelectedPair,
    setStartTime,
    setEndTime,
    handleFetchData,
    resetForm,
  };
};
