'use client';

import React from 'react';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { Loading } from '@/components/ui/Loading';

interface OHLCVFormProps {
  selectedExchange: string;
  selectedPair: string;
  startTime: string;
  endTime: string;
  availableExchanges: string[];
  availablePairs: string[];
  availabilityLoading: boolean;
  dataLoading: boolean;
  onExchangeChange: (exchange: string) => void;
  onPairChange: (pair: string) => void;
  onStartTimeChange: (time: string) => void;
  onEndTimeChange: (time: string) => void;
  onFetchData: () => void;
  onReset: () => void;
}

export const OHLCVForm: React.FC<OHLCVFormProps> = ({
  selectedExchange,
  selectedPair,
  startTime,
  endTime,
  availableExchanges,
  availablePairs,
  availabilityLoading,
  dataLoading,
  onExchangeChange,
  onPairChange,
  onStartTimeChange,
  onEndTimeChange,
  onFetchData,
  onReset,
}) => {
  const isFormValid = selectedExchange && selectedPair && startTime && endTime;

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6">
      <h3 className="text-lg font-medium text-gray-900 mb-4">OHLCV Data Query</h3>

      {availabilityLoading ? (
        <Loading text="Loading available exchanges..." />
      ) : (
        <div className="space-y-4">
          {/* Exchange Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Exchange
            </label>
            <select
              value={selectedExchange}
              onChange={(e) => onExchangeChange(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">Select an exchange</option>
              {availableExchanges.map((exchange) => (
                <option key={exchange} value={exchange}>
                  {exchange}
                </option>
              ))}
            </select>
          </div>

          {/* Pair Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Trading Pair
            </label>
            <select
              value={selectedPair}
              onChange={(e) => onPairChange(e.target.value)}
              disabled={!selectedExchange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <option value="">Select a trading pair</option>
              {availablePairs.map((pair) => (
                <option key={pair} value={pair}>
                  {pair}
                </option>
              ))}
            </select>
          </div>

          {/* Time Range */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="Start Time"
              type="datetime-local"
              value={startTime}
              onChange={onStartTimeChange}
              required
            />
            <Input
              label="End Time"
              type="datetime-local"
              value={endTime}
              onChange={onEndTimeChange}
              required
            />
          </div>

          {/* Action Buttons */}
          <div className="flex items-center space-x-4 pt-4">
            <Button
              onClick={onFetchData}
              disabled={!isFormValid || dataLoading}
              className="min-w-[120px]"
            >
              {dataLoading ? 'Fetching...' : 'Fetch Data'}
            </Button>

            <Button
              onClick={onReset}
              variant="secondary"
              disabled={dataLoading}
            >
              Reset
            </Button>
          </div>

          {/* Form Validation */}
          {!isFormValid && (selectedExchange || selectedPair || startTime || endTime) && (
            <p className="text-sm text-amber-600">
              Please fill in all fields to fetch OHLCV data.
            </p>
          )}
        </div>
      )}
    </div>
  );
};
