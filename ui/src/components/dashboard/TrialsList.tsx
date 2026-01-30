'use client';

import React from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getTrialsForExperiment, getTrialPerformanceMetrics } from '@/services/trials';
import { TrialsModel } from '@/types/api-types';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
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
        <div className="bg-red-50 border border-red-100 rounded-md p-3">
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
        <p className="text-sm text-text-muted">No trials found for this experiment.</p>
      </div>
    );
  }

  return (
    <div className="pl-8 pr-6 py-4">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-surface-border">
          <thead className="bg-card-header">
            <tr>
              <th className="px-4 py-1.5 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                Trial ID
              </th>
              <th className="px-4 py-1.5 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                Status
              </th>
              <th className="px-4 py-1.5 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                Number of Iterations
              </th>
              <th className="px-4 py-1.5 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                ROI
              </th>
              <th className="px-4 py-1.5 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                Net Profit
              </th>
              <th className="px-4 py-1.5 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="bg-card divide-y divide-surface-border">
            {trials.map((trial) => (
              <TrialRow
                key={trial.id}
                trial={trial}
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
  formatPercentage: (value: number | null | undefined) => string;
  formatCurrency: (value: number | null | undefined) => string;
  onTrialClick: (trialId: string) => void;
}

const TrialRow: React.FC<TrialRowProps> = ({
  trial,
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
      className="cursor-pointer transition-colors duration-150 hover:bg-surface-border/20"
    >
      <td className="px-4 py-1.5.5 whitespace-nowrap text-sm text-text" onClick={(e) => e.stopPropagation()}>
        <Link href={`/dashboard/trial/${trial.id}`} className="text-accent hover:underline font-mono">
          {trial.id}
        </Link>
      </td>
      <td className="px-4 py-1.5.5 whitespace-nowrap text-sm text-text">
        <Badge variant="status" status={trial.status} />
      </td>
      <td className="px-4 py-1.5.5 whitespace-nowrap text-sm text-text">
        {trial.num_iterations !== undefined ? trial.num_iterations : 'N/A'}
      </td>
      <td className="px-4 py-1.5.5 whitespace-nowrap text-sm text-text">
        {metricsLoading ? (
          <span className="text-text-muted">Loading...</span>
        ) : (
          formatPercentage(latestMetrics.roi)
        )}
      </td>
      <td className="px-4 py-1.5.5 whitespace-nowrap text-sm text-text">
        {metricsLoading ? (
          <span className="text-text-muted">Loading...</span>
        ) : (
          formatCurrency(latestMetrics.netProfit)
        )}
      </td>
      <td className="px-4 py-1.5.5 whitespace-nowrap text-sm text-text">
        <Button
          onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
            e.stopPropagation();
            router.push(
              `/agent/run?scenario=existing_strategy&trial_id=${encodeURIComponent(
                trial.id
              )}&trial_status=${encodeURIComponent(trial.status)}`
            );
          }}
          variant="secondary"
          className="px-3 py-1 text-xs"
          title="Open Agent Run"
        >
          AI
        </Button>
      </td>
    </tr>
  );
};
