import React from 'react';
import { Select } from '@/components/common/Select';
import { Experiment, Trial } from '@/hooks/common/useExperiments';

interface PerformanceControlsProps {
  experiments: Experiment[];
  trials: Record<string, Trial[]>;
  selectedExperiment: string;
  selectedTrial: string;
  onExperimentChange: (experiment: string) => void;
  onTrialChange: (trial: string) => void;
  onRefresh: () => void;
  isLoading: boolean;
}

export const PerformanceControls = ({
  experiments,
  trials,
  selectedExperiment,
  selectedTrial,
  onExperimentChange,
  onTrialChange,
  onRefresh,
  isLoading
}: PerformanceControlsProps) => {
  return (
    <div className="space-y-4 mb-6">
      <Select
        value={selectedExperiment}
        onChange={(value) => {
          onExperimentChange(value);
          onTrialChange('');
        }}
        options={experiments.map(exp => ({
          value: exp.id,
          label: exp.name
        }))}
        placeholder="Select Experiment"
      />
      
      {selectedExperiment && (
        <Select
          value={selectedTrial}
          onChange={onTrialChange}
          options={trials[selectedExperiment]?.map(trial => ({
            value: trial.id,
            label: `Trial ${trial.id} (${trial.status})`
          })) || []}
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