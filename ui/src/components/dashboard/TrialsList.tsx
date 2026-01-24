'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getTrialsForExperiment, getTrialPerformanceMetrics } from '@/services/trials';
import { TrialsModel } from '@/types/api-types';
import { Loading } from '@/components/ui/Loading';

interface TrialsListProps {
  experimentId: string;
}

export const TrialsList: React.FC<TrialsListProps> = ({ experimentId }) => {
  const router = useRouter();

  const {
    data: trials,
    isLoading: loading,
    error,
  } = useQuery({
    queryKey: ['trials', experimentId],
    queryFn: () => getTrialsForExperiment(experimentId),
    enabled: !!experimentId,
  });

  const getStatusBadgeClass = (status: string) => {
    const lowerStatus = status.toLowerCase();
    if (lowerStatus === 'success') {
      return 'bg-green-100 text-green-800';
    }
    if (lowerStatus === 'running') {
      return 'bg-yellow-100 text-yellow-800';
    }
    if (lowerStatus === 'failed') {
      return 'bg-red-100 text-red-800';
    }
    return 'bg-gray-100 text-gray-800';
  };

  const formatPercentage = (value: number | null | undefined): string => {
    if (value === null || value === undefined) return 'N/A';
    // ROI might be a decimal (0.05 = 5%) or already a percentage (5 = 5%)
    // If it's less than 1, assume it's a decimal and multiply by 100
    const percentage = value < 1 && value > -1 ? value * 100 : value;
    return `${percentage.toFixed(2)}%`;
  };

  const formatCurrency = (value: number | null | undefined): string => {
    if (value === null || value === undefined) return 'N/A';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);
  };

  const handleTrialClick = (trialId: string) => {
    router.push(`/dashboard/trial/${trialId}`);
  };

  if (loading) {
    return (
      <div className="pl-8 pr-6 py-4">
        <Loading text="Loading trials..." size="small" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="pl-8 pr-6 py-4">
        <div className="bg-red-50 border border-red-200 rounded-md p-3">
          <p className="text-red-800 text-sm">
            Error loading trials: {error?.message || 'Unknown error'}
          </p>
        </div>
      </div>
    );
  }

  if (!trials || trials.length === 0) {
    return (
      <div className="pl-8 pr-6 py-4">
        <p className="text-sm text-gray-600">No trials found for this experiment.</p>
      </div>
    );
  }

  return (
    <div className="pl-8 pr-6 py-4">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-100">
            <tr>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                Trial ID
              </th>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                Status
              </th>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                Number of Iterations
              </th>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                ROI
              </th>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                Net Profit
              </th>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {trials.map((trial) => (
              <TrialRow
                key={trial.id}
                trial={trial}
                getStatusBadgeClass={getStatusBadgeClass}
                formatPercentage={formatPercentage}
                formatCurrency={formatCurrency}
                onTrialClick={handleTrialClick}
              />
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

interface TrialRowProps {
  trial: TrialsModel;
  getStatusBadgeClass: (status: string) => string;
  formatPercentage: (value: number | null | undefined) => string;
  formatCurrency: (value: number | null | undefined) => string;
  onTrialClick: (trialId: string) => void;
}

const TrialRow: React.FC<TrialRowProps> = ({
  trial,
  getStatusBadgeClass,
  formatPercentage,
  formatCurrency,
  onTrialClick,
}) => {
  const router = useRouter();

  const {
    data: performanceMetrics,
    isLoading: metricsLoading,
  } = useQuery({
    queryKey: ['trial-performance', trial.id],
    queryFn: () => getTrialPerformanceMetrics(trial.id),
    enabled: !!trial.id,
  });

  // Get the latest ROI and Net Profit from performance metrics
  const latestMetrics = React.useMemo(() => {
    if (!performanceMetrics || performanceMetrics.length === 0) {
      return { roi: null, netProfit: null };
    }
    // Metrics are returned in chronological order, get the last one
    const latest = performanceMetrics[performanceMetrics.length - 1];
    return {
      roi: latest.roi,
      netProfit: latest.net_profit,
    };
  }, [performanceMetrics]);

  return (
    <tr
      onClick={() => onTrialClick(trial.id)}
      className="cursor-pointer transition-colors duration-150 hover:bg-gray-50"
    >
      <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
        {trial.id}
      </td>
      <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
        <span
          className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusBadgeClass(
            trial.status
          )}`}
        >
          {trial.status}
        </span>
      </td>
      <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
        {trial.num_iterations !== undefined ? trial.num_iterations : 'N/A'}
      </td>
      <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
        {metricsLoading ? (
          <span className="text-gray-400">Loading...</span>
        ) : (
          formatPercentage(latestMetrics.roi)
        )}
      </td>
      <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
        {metricsLoading ? (
          <span className="text-gray-400">Loading...</span>
        ) : (
          formatCurrency(latestMetrics.netProfit)
        )}
      </td>
      <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
        <button
          onClick={(e) => {
            e.stopPropagation();
            router.push(
              `/agent/run?scenario=existing_strategy&trial_id=${encodeURIComponent(
                trial.id
              )}&trial_status=${encodeURIComponent(trial.status)}`
            );
          }}
          className="px-3 py-1 text-xs font-medium text-blue-600 bg-blue-50 hover:bg-blue-100 rounded-md transition-colors"
          title="Open Agent Run"
        >
          AI
        </button>
      </td>
    </tr>
  );
};
