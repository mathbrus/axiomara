'use client';

import React, { useState, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getExperiments } from '@/services/experiments';
import { ExperimentsModel } from '@/types/api-types';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Loading } from '@/components/ui/Loading';
import { TrialsList } from '@/components/dashboard/TrialsList';

type StatusFilter = 'all' | 'success' | 'running' | 'failed';

interface ExperimentsListProps {
  expandedExperimentId?: string | null;
  onToggleExpansion?: (experimentId: string) => void;
}

export const ExperimentsList: React.FC<ExperimentsListProps> = ({
  expandedExperimentId: externalExpandedId,
  onToggleExpansion: externalOnToggle,
}) => {
  const router = useRouter();
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
  const [internalExpandedId, setInternalExpandedId] = useState<string | null>(null);

  // Use external state if provided, otherwise use internal state
  const expandedExperimentId = externalExpandedId !== undefined ? externalExpandedId : internalExpandedId;
  const handleToggleExpansion = (experimentId: string) => {
    if (externalOnToggle) {
      // External control: just call the callback with the experiment ID
      externalOnToggle(experimentId);
    } else {
      // Internal control: toggle the expanded state
      setInternalExpandedId(expandedExperimentId === experimentId ? null : experimentId);
    }
  };

  const {
    data: experiments,
    isLoading: loading,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: ['experiments'],
    queryFn: getExperiments,
  });

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleString();
    } catch {
      return dateString;
    }
  };

  const calculateExecutionTime = (createdAt: string, completedAt: string | null): string => {
    if (!completedAt) {
      return 'N/A';
    }
    try {
      const start = new Date(createdAt).getTime();
      const end = new Date(completedAt).getTime();
      const diffMs = end - start;

      const seconds = Math.floor(diffMs / 1000);
      const minutes = Math.floor(seconds / 60);
      const hours = Math.floor(minutes / 60);
      const days = Math.floor(hours / 24);

      if (days > 0) {
        return `${days}d ${hours % 24}h ${minutes % 60}m`;
      }
      if (hours > 0) {
        return `${hours}h ${minutes % 60}m ${seconds % 60}s`;
      }
      if (minutes > 0) {
        return `${minutes}m ${seconds % 60}s`;
      }
      return `${seconds}s`;
    } catch {
      return 'N/A';
    }
  };

  // Filter experiments by status
  const filteredExperiments = useMemo(() => {
    if (!experiments) return [];
    if (statusFilter === 'all') return experiments;

    return experiments.filter((exp) => {
      const lowerStatus = exp.status.toLowerCase();
      return lowerStatus === statusFilter;
    });
  }, [experiments, statusFilter]);

  const handleRowClick = (experimentId: string) => {
    handleToggleExpansion(experimentId);
  };

  return (
    <div className="space-y-6">
      <Card overflowHidden padding="none">
        <Card.Header>
          <div className="flex items-center gap-4">
            <Card.Header.Title>Experiments</Card.Header.Title>
            <div className="flex items-center gap-2">
              <label htmlFor="status-filter" className="text-sm text-text">
                Status:
              </label>
              <select
                id="status-filter"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value as StatusFilter)}
                className="px-3 py-1.5 text-sm border border-surface-border rounded-md focus:outline-none focus:ring-2 focus:ring-accent focus:border-accent"
              >
                <option value="all">All</option>
                <option value="success">Successful</option>
                <option value="running">Running</option>
                <option value="failed">Failed</option>
              </select>
            </div>
          </div>
          <Button
            onClick={() => refetch()}
            disabled={isFetching}
            variant="ghost"
            className="p-2"
            title="Refresh experiments"
          >
            <svg
              className={`w-5 h-5 ${isFetching ? 'animate-spin' : ''}`}
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
              />
            </svg>
          </Button>
        </Card.Header>

        {/* Content area */}
        {loading ? (
          <div className="p-8">
            <Loading text="Loading experiments..." />
          </div>
        ) : error ? (
          <div className="p-4">
            <div className="bg-red-50 border border-red-100 rounded-md p-4">
              <p className="text-red-800">
                Error loading experiments: {error?.message || 'Unknown error'}
              </p>
            </div>
          </div>
        ) : !filteredExperiments || filteredExperiments.length === 0 ? (
          <div className="p-8 text-center">
            <p className="text-text-muted">
              {statusFilter === 'all'
                ? 'No experiments found.'
                : `No ${statusFilter} experiments found.`}
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-surface-border">
              <thead className="bg-card-header">
                <tr>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    ID
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Created At
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Execution Time
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Number of Trials
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Action
                  </th>
                </tr>
              </thead>
              <tbody className="bg-card divide-y divide-surface-border">
                {filteredExperiments.map((experiment: ExperimentsModel) => {
                  const isExpanded = expandedExperimentId === experiment.id;
                  return (
                    <React.Fragment key={experiment.id}>
                      <tr
                        onClick={() => handleRowClick(experiment.id)}
                        className={`
                          cursor-pointer transition-colors duration-150
                          ${isExpanded
                            ? 'bg-blue-50 hover:bg-blue-100'
                            : 'hover:bg-surface'
                          }
                        `}
                      >
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text font-mono">
                          {experiment.id}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          <Badge variant="status" status={experiment.status} />
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          {formatDate(experiment.created_at)}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          {calculateExecutionTime(experiment.created_at, experiment.completed_at)}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          {experiment.num_trials}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text" onClick={(e) => e.stopPropagation()}>
                          <Button
                            onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                              e.stopPropagation();
                              router.push(`/dashboard/experiment/launch?experiment_id=${encodeURIComponent(experiment.id)}`);
                            }}
                            variant="secondary"
                            className="px-3 py-1 text-xs"
                            title="Rerun experiment"
                          >
                            Rerun
                          </Button>
                        </td>
                      </tr>
                      {/* Expanded trials sublist */}
                      {isExpanded && (
                        <tr>
                          <td colSpan={6} className="px-0 py-0 bg-card">
                            <TrialsList experimentId={experiment.id} />
                          </td>
                        </tr>
                      )}
                    </React.Fragment>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
};
