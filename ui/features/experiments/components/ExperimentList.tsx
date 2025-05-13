import React from 'react';
import { Experiment, Trial } from '@/types';

interface ExperimentListProps {
  experiments: Experiment[];
  trials: Record<string, Trial[]>;
  selectedTrial: Trial | null;
  onTrialSelect: (trial: Trial) => void;
}

export const ExperimentList: React.FC<ExperimentListProps> = ({
  experiments,
  trials,
  selectedTrial,
  onTrialSelect,
}) => {
  const formatDate = (timestamp: number) => {
    return new Date(timestamp * 1000).toLocaleString();
  };

  return (
    <div className="space-y-4">
      {experiments.map((experiment) => (
        <div key={experiment.id} className="border-b border-gray-200 pb-4">
          <h3 className="text-lg font-medium text-gray-800">{experiment.name}</h3>
          <p className="text-sm text-gray-600 mb-2">{experiment.description}</p>
          
          <div className="space-y-2">
            {trials[experiment.id]?.map((trial) => (
              <button
                key={trial.id}
                onClick={() => onTrialSelect(trial)}
                className={`w-full text-left px-3 py-2 text-sm rounded ${
                  selectedTrial?.id === trial.id
                    ? 'bg-blue-50 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-50'
                }`}
              >
                Trial {trial.id} - {trial.status}
              </button>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}; 