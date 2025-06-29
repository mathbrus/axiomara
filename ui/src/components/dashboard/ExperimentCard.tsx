'use client';

import React from 'react';
import { format } from 'date-fns';
import { ExperimentsModel, TrialsModel } from '@/types/api-types';
import { Button } from '@/components/ui/Button';
import { Loading } from '@/components/ui/Loading';

interface ExperimentCardProps {
  experiment: ExperimentsModel;
  trials?: TrialsModel[];
  trialsLoading?: boolean;
  isExpanded?: boolean;
  onToggleExpansion: () => void;
}

export const ExperimentCard: React.FC<ExperimentCardProps> = ({
  experiment,
  trials,
  trialsLoading,
  isExpanded,
  onToggleExpansion,
}) => {
  const formatDate = (dateString: string) => {
    try {
      return format(new Date(dateString), 'MMM dd, yyyy HH:mm');
    } catch {
      return dateString;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'running':
        return 'bg-yellow-100 text-yellow-800';
      case 'success':
        return 'bg-green-100 text-green-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg shadow-sm">
      <div className="p-6">
        <div className="flex items-center justify-between">
          <div className="flex-1">
            <h3 className="text-lg font-semibold text-gray-900">
              {experiment.strategy_name}
            </h3>
            <p className="text-sm text-gray-600 mt-1">
              ID: {experiment.id}
            </p>
            <p className="text-sm text-gray-600">
              Created: {formatDate(experiment.created_at)}
            </p>
          </div>

          <div className="flex items-center space-x-4">
            <div className="text-right">
              <p className="text-sm font-medium text-gray-900">
                {experiment.num_trials} Trials
              </p>
            </div>

            <Button
              onClick={onToggleExpansion}
              variant="secondary"
              className="text-sm"
            >
              {isExpanded ? 'Hide Trials' : 'Show Trials'}
            </Button>
          </div>
        </div>
      </div>

      {isExpanded && (
        <div className="border-t border-gray-200 bg-gray-50">
          <div className="p-6">
            <h4 className="text-md font-medium text-gray-900 mb-4">Trials</h4>

            {trialsLoading ? (
              <Loading text="Loading trials..." size="small" />
            ) : trials && trials.length > 0 ? (
              <div className="space-y-3">
                {trials.map((trial) => (
                  <div
                    key={trial.id}
                    className="bg-white border border-gray-200 rounded-md p-4"
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">
                          Trial {trial.id}
                        </p>
                        <p className="text-xs text-gray-600">
                          Created: {formatDate(trial.created_at)}
                        </p>
                        {trial.completed_at && (
                          <p className="text-xs text-gray-600">
                            Completed: {formatDate(trial.completed_at)}
                          </p>
                        )}
                      </div>

                      <span
                        className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(
                          trial.status
                        )}`}
                      >
                        {trial.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-600">No trials found for this experiment.</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
