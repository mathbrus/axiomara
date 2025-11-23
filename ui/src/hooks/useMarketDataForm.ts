'use client';

import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { createMarketData } from '@/services/market-data';
import { CreateMarketDataObjectRequest } from '@/types/api-types';

const createInitialFormState = (): CreateMarketDataObjectRequest => {
  // Generate default start and end times (start: 1 day ago, end: now)
  const now = new Date();
  const oneDayAgo = new Date(now.getTime() - 24 * 60 * 60 * 1000);

  // Convert to ISO 8601 format
  const defaultSince = oneDayAgo.toISOString();
  const defaultUntil = now.toISOString();

  return {
    exchange: '',
    pair: '',
    since: defaultSince,
    until: defaultUntil,
    candle_interval: '1h',
  };
};

export const useMarketDataForm = (onSuccess?: () => void) => {
  const router = useRouter();
  const [formData, setFormData] = useState<CreateMarketDataObjectRequest>(createInitialFormState);
  const [validationError, setValidationError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: createMarketData,
    onSuccess: () => {
      // Reset form after successful submission
      setFormData(createInitialFormState());
      setValidationError(null);

      // Call the success callback if provided, otherwise navigate back
      if (onSuccess) {
        onSuccess();
      } else {
        // Navigate back to market data list after a short delay
        setTimeout(() => {
          router.push('/market_data');
        }, 2000);
      }
    },
  });

  // Update functions for each field
  const updateExchange = (value: string) => {
    setFormData(prev => ({ ...prev, exchange: value }));
    // Clear validation error when user starts typing
    if (validationError) setValidationError(null);
  };

  const updatePair = (value: string) => {
    setFormData(prev => ({ ...prev, pair: value }));
    if (validationError) setValidationError(null);
  };

  const updateSince = (value: string) => {
    setFormData(prev => ({ ...prev, since: value }));
    if (validationError) setValidationError(null);
  };

  const updateUntil = (value: string) => {
    setFormData(prev => ({ ...prev, until: value }));
    if (validationError) setValidationError(null);
  };

  const updateCandleInterval = (value: string) => {
    setFormData(prev => ({ ...prev, candle_interval: value }));
    if (validationError) setValidationError(null);
  };

  // Validation logic
  const validateForm = (): string | null => {
    // Check all required fields are filled
    if (!formData.exchange.trim()) {
      return 'Exchange is required.';
    }
    if (!formData.pair.trim()) {
      return 'Pair is required.';
    }
    if (!formData.since.trim()) {
      return 'Start time (since) is required.';
    }
    if (!formData.until.trim()) {
      return 'End time (until) is required.';
    }
    if (!formData.candle_interval.trim()) {
      return 'Candle interval is required.';
    }

    // Validate ISO 8601 format for dates
    const sinceDate = new Date(formData.since);
    const untilDate = new Date(formData.until);

    if (isNaN(sinceDate.getTime())) {
      return 'Start time must be in valid ISO 8601 format (e.g., 2024-01-01T12:00:00Z or 2024-01-01T12:00:00.000Z).';
    }
    if (isNaN(untilDate.getTime())) {
      return 'End time must be in valid ISO 8601 format (e.g., 2024-01-01T12:00:00Z or 2024-01-01T12:00:00.000Z).';
    }

    // Ensure until is after since
    if (untilDate <= sinceDate) {
      return 'End time must be after start time.';
    }

    // Additional validation: ensure time range is reasonable (not too far in the past/future)
    const now = new Date();
    const maxPastDate = new Date(now.getTime() - 10 * 365 * 24 * 60 * 60 * 1000); // 10 years ago
    const maxFutureDate = new Date(now.getTime() + 365 * 24 * 60 * 60 * 1000); // 1 year from now

    if (sinceDate < maxPastDate) {
      return 'Start time cannot be more than 10 years in the past.';
    }
    if (untilDate > maxFutureDate) {
      return 'End time cannot be more than 1 year in the future.';
    }

    return null;
  };

  const submitForm = () => {
    const error = validateForm();
    setValidationError(error);
    if (!error) {
      mutation.mutate(formData);
    }
  };

  return {
    formData,
    updateExchange,
    updatePair,
    updateSince,
    updateUntil,
    updateCandleInterval,
    submitForm,
    isSubmitting: mutation.isPending,
    isSuccess: mutation.isSuccess,
    error: mutation.error?.message || null,
    validationError,
    validateForm,
  };
};
