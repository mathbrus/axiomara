'use client';

import React from 'react';
import { useMarketDataForm } from '@/hooks/useMarketDataForm';
import { Button, Input } from '@/components/ui';

interface MarketDataFormProps {
  onSuccess?: () => void;
}

// Helper function to convert ISO 8601 to datetime-local format
const isoToDatetimeLocal = (isoString: string): string => {
  if (!isoString) return '';
  const date = new Date(isoString);
  if (isNaN(date.getTime())) return '';
  // Format: YYYY-MM-DDTHH:mm
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  return `${year}-${month}-${day}T${hours}:${minutes}`;
};

// Helper function to convert datetime-local to ISO 8601 format
const datetimeLocalToIso = (datetimeLocal: string): string => {
  if (!datetimeLocal) return '';
  // datetime-local format is YYYY-MM-DDTHH:mm, we need to add seconds and timezone
  const date = new Date(datetimeLocal);
  if (isNaN(date.getTime())) return '';
  return date.toISOString();
};

export const MarketDataForm: React.FC<MarketDataFormProps> = ({ onSuccess }) => {
  const {
    formData,
    updateExchange,
    updatePair,
    updateSince,
    updateUntil,
    updateCandleInterval,
    submitForm,
    isSubmitting,
    isSuccess,
    error,
    validationError,
  } = useMarketDataForm(onSuccess);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    submitForm();
  };

  // Convert ISO dates to datetime-local for display
  const sinceDatetimeLocal = isoToDatetimeLocal(formData.since);
  const untilDatetimeLocal = isoToDatetimeLocal(formData.until);

  // Handlers that convert datetime-local to ISO
  const handleSinceChange = (value: string) => {
    const isoValue = datetimeLocalToIso(value);
    updateSince(isoValue);
  };

  const handleUntilChange = (value: string) => {
    const isoValue = datetimeLocalToIso(value);
    updateUntil(isoValue);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-8">
      {/* Market Data Details Section */}
      <div className="bg-white border border-surface-border rounded-lg p-6">
        <h3 className="text-lg font-medium text-text mb-4">Market Data Details</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label="Exchange"
            value={formData.exchange}
            onChange={updateExchange}
            placeholder="e.g. binance, bitfinex, coinbase"
            required
          />
          <Input
            label="Pair"
            value={formData.pair}
            onChange={updatePair}
            placeholder="BTC/USD"
            required
          />
        </div>
      </div>

      {/* Time Range Section */}
      <div className="bg-white border border-surface-border rounded-lg p-6">
        <h3 className="text-lg font-medium text-text mb-4">Time Range</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label="Start Time (Since)"
            type="datetime-local"
            value={sinceDatetimeLocal}
            onChange={handleSinceChange}
            required
          />
          <Input
            label="End Time (Until)"
            type="datetime-local"
            value={untilDatetimeLocal}
            onChange={handleUntilChange}
            required
          />
        </div>
      </div>

      {/* Candle Interval Section */}
      <div className="bg-white border border-surface-border rounded-lg p-6">
        <h3 className="text-lg font-medium text-text mb-4">Candle Configuration</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label="Candle Interval"
            value={formData.candle_interval}
            onChange={updateCandleInterval}
            placeholder="1h, 1d, 1m"
            required
          />
        </div>
      </div>

      {/* Submit Section */}
      <div className="bg-white border border-surface-border rounded-lg p-6">
        <div className="flex items-center justify-between">
          <div className="space-y-2">
            {validationError && (
              <p className="text-red-600 text-sm">{validationError}</p>
            )}
            {error && (
              <p className="text-red-600 text-sm">Error: {error}</p>
            )}
            {isSuccess && (
              <p className="text-green-600 text-sm">
                Market data creation submitted successfully! Redirecting to market data list...
              </p>
            )}
          </div>

          <Button
            type="submit"
            disabled={isSubmitting || isSuccess}
            className="min-w-[120px]"
          >
            {isSubmitting ? 'Submitting...' : 'Create Market Data'}
          </Button>
        </div>
      </div>
    </form>
  );
};
