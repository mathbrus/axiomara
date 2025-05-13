import React from 'react';
import { OHLCVAvailability } from '@/types';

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

export const OHLCVControls: React.FC<OHLCVControlsProps> = ({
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
  isLoading,
}) => {
  const isPairSelectDisabled = !selectedExchange || isLoading;
  const isTimestampInputsDisabled = !selectedPair || isLoading;

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Exchange
          </label>
          <select
            value={selectedExchange}
            onChange={(e) => onExchangeChange(e.target.value)}
            className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            disabled={isLoading}
          >
            <option value="">Select Exchange</option>
            {availability.exchanges.map((exchange) => (
              <option key={exchange} value={exchange}>
                {exchange}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Trading Pair
          </label>
          <select
            value={selectedPair}
            onChange={(e) => onPairChange(e.target.value)}
            className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            disabled={isPairSelectDisabled}
          >
            <option value="">Select Pair</option>
            {selectedExchange &&
              availability.pairs_by_exchange[selectedExchange]?.map((pair) => (
                <option key={pair} value={pair}>
                  {pair}
                </option>
              ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Start Date
          </label>
          <input
            type="datetime-local"
            value={startTimestamp}
            onChange={(e) => onStartTimestampChange(e.target.value)}
            className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            disabled={isTimestampInputsDisabled}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            End Date
          </label>
          <input
            type="datetime-local"
            value={endTimestamp}
            onChange={(e) => onEndTimestampChange(e.target.value)}
            className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            disabled={isTimestampInputsDisabled}
          />
        </div>
      </div>

      <div className="flex justify-end">
        <button
          onClick={onRefresh}
          disabled={isLoading || !selectedExchange || !selectedPair || !startTimestamp || !endTimestamp}
          className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? 'Loading...' : 'Load Data'}
        </button>
      </div>
    </div>
  );
}; 