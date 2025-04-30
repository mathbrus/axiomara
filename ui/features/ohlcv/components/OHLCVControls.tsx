import React from 'react';
import { Select } from '@/components/common/Select';
import { OHLCVAvailability } from '@/types/api.types';
import { Button } from '@/components/common/Button/Button';

interface OHLCVControlsProps {
  availability: OHLCVAvailability;
  selectedExchange: string;
  selectedPair: string;
  startTimestamp: string;
  endTimestamp: string;
  onExchangeChange: (exchange: string) => void;
  onPairChange: (pair: string) => void;
  onStartTimestampChange: (timestamp: string) => void;
  onEndTimestampChange: (timestamp: string) => void;
  onRefresh: () => void;
  isLoading: boolean;
}

export const OHLCVControls = ({
  availability,
  selectedExchange,
  selectedPair,
  startTimestamp,
  endTimestamp,
  onExchangeChange,
  onPairChange,
  onStartTimestampChange,
  onEndTimestampChange,
  onRefresh,
  isLoading
}: OHLCVControlsProps) => {
  const isValidTimestamp = (timestamp: string) => {
    const num = Number(timestamp);
    return !isNaN(num) && num > 0;
  };

  const isFormValid = 
    selectedExchange && 
    selectedPair && 
    isValidTimestamp(startTimestamp) && 
    isValidTimestamp(endTimestamp) &&
    Number(startTimestamp) < Number(endTimestamp);

  return (
    <div className="space-y-4 mb-6">
      <Select
        value={selectedExchange}
        onChange={(value) => {
          onExchangeChange(value);
          onPairChange('');
        }}
        options={availability.exchanges}
        placeholder="Select Exchange"
      />
      
      {selectedExchange && (
        <Select
          value={selectedPair}
          onChange={onPairChange}
          options={availability.pairs_by_exchange[selectedExchange] || []}
          placeholder="Select Pair"
        />
      )}

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Start Timestamp
          </label>
          <input
            type="number"
            value={startTimestamp}
            onChange={(e) => onStartTimestampChange(e.target.value)}
            placeholder="Unix timestamp"
            className="p-2 border rounded block w-full focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
            min="0"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            End Timestamp
          </label>
          <input
            type="number"
            value={endTimestamp}
            onChange={(e) => onEndTimestampChange(e.target.value)}
            placeholder="Unix timestamp"
            className="p-2 border rounded block w-full focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
            min={startTimestamp || "0"}
          />
        </div>
      </div>

      <Button
        onClick={onRefresh}
        disabled={isLoading || !isFormValid}
        variant="primary"
        size="md"
      >
        {isLoading ? 'Loading...' : 'Refresh Data'}
      </Button>
    </div>
  );
}; 