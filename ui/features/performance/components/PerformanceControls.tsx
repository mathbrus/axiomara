import React from 'react';
import { Select } from '@/components/common/Select';
import { PerformanceAvailability } from '@/types/api.types';

interface PerformanceControlsProps {
  availability: PerformanceAvailability;
  selectedStrategy: string;
  selectedExperiment: string;
  selectedTrial: string;
  onStrategyChange: (strategy: string) => void;
  onExperimentChange: (experiment: string) => void;
  onTrialChange: (trial: string) => void;
  onRefresh: () => void;
  isLoading: boolean;
}

export const PerformanceControls = ({
  availability,
  selectedStrategy,
  selectedExperiment,
  selectedTrial,
  onStrategyChange,
  onExperimentChange,
  onTrialChange,
  onRefresh,
  isLoading
}: PerformanceControlsProps) => {
  return (
    <div className="space-y-4 mb-6">
      <Select
        value={selectedStrategy}
        onChange={(value) => {
          onStrategyChange(value);
          onExperimentChange('');
          onTrialChange('');
        }}
        options={availability.strategies}
        placeholder="Select Strategy"
      />
      
      {selectedStrategy && (
        <Select
          value={selectedExperiment}
          onChange={(value) => {
            onExperimentChange(value);
            onTrialChange('');
          }}
          options={availability.experiments_by_strategy[selectedStrategy] || []}
          placeholder="Select Experiment"
        />
      )}
      
      {selectedExperiment && (
        <Select
          value={selectedTrial}
          onChange={onTrialChange}
          options={availability.trials_by_experiment[`${selectedStrategy}.${selectedExperiment}`] || []}
          placeholder="Select Trial"
        />
      )}

      <button
        onClick={onRefresh}
        disabled={isLoading}
        className={`w-full p-2 rounded text-white font-medium
          ${isLoading 
            ? 'bg-blue-300 cursor-not-allowed' 
            : 'bg-blue-500 hover:bg-blue-600'
          }`}
      >
        {isLoading ? 'Loading...' : 'Refresh Data'}
      </button>
    </div>
  );
}; 