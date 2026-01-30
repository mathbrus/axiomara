'use client';

import React, { useState, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  getTrialPerformanceMetrics,
  getTrialOperationsMetrics,
} from '@/services/trials';
import {
  TrialPerformanceModel,
  TrialOperationsModel,
} from '@/types/api-types';
import { TimeSeriesChart, TimeSeries } from '@/components/shared/TimeSeriesChart';
import { Loading } from '@/components/ui/Loading';

interface TrialMetricsTabProps {
  trialId: string;
  trialStatus: string;
}

type MetricType =
  | 'roi'
  | 'net_profit'
  | 'portfolio_value'
  | 'total_filled_orders'
  | 'total_completed_transfers'
  | 'total_fees_paid'
  | 'total_risk_management_pnl_guardrail_orders'
  | 'total_risk_management_exposure_guardrail_orders'
  | 'total_rebalancing_transfers';

interface MetricOption {
  value: MetricType;
  label: string;
  category: 'performance' | 'operations';
}

const METRIC_OPTIONS: MetricOption[] = [
  { value: 'roi', label: 'ROI', category: 'performance' },
  { value: 'net_profit', label: 'Net Profit', category: 'performance' },
  { value: 'portfolio_value', label: 'Portfolio Value', category: 'performance' },
  { value: 'total_filled_orders', label: 'Total Filled Orders', category: 'operations' },
  { value: 'total_completed_transfers', label: 'Total Completed Transfers', category: 'operations' },
  { value: 'total_fees_paid', label: 'Total Fees Paid', category: 'operations' },
  {
    value: 'total_risk_management_pnl_guardrail_orders',
    label: 'Total Risk Management PnL Guardrail Orders',
    category: 'operations',
  },
  {
    value: 'total_risk_management_exposure_guardrail_orders',
    label: 'Total Risk Management Exposure Guardrail Orders',
    category: 'operations',
  },
  {
    value: 'total_rebalancing_transfers',
    label: 'Total Rebalancing Transfers',
    category: 'operations',
  },
];

export const TrialMetricsTab: React.FC<TrialMetricsTabProps> = ({
  trialId,
  trialStatus,
}) => {
  const [selectedMetric, setSelectedMetric] = useState<MetricType>('roi');

  const selectedMetricOption = METRIC_OPTIONS.find((opt) => opt.value === selectedMetric);
  const isPerformanceMetric = selectedMetricOption?.category === 'performance';

  // Fetch performance metrics
  const {
    data: performanceMetrics,
    isLoading: performanceLoading,
    error: performanceError,
  } = useQuery({
    queryKey: ['trial-performance', trialId],
    queryFn: () => getTrialPerformanceMetrics(trialId),
    enabled: isPerformanceMetric && trialStatus.toLowerCase() === 'success',
  });

  // Fetch operations metrics
  const {
    data: operationsMetrics,
    isLoading: operationsLoading,
    error: operationsError,
  } = useQuery({
    queryKey: ['trial-operations', trialId],
    queryFn: () => getTrialOperationsMetrics(trialId),
    enabled: !isPerformanceMetric && trialStatus.toLowerCase() === 'success',
  });

  const isLoading = performanceLoading || operationsLoading;
  const error = performanceError || operationsError;

  // Transform data to TimeSeries format
  const timeSeries: TimeSeries[] = useMemo(() => {
    if (trialStatus.toLowerCase() !== 'success') return [];

    let data: Array<{ timestamp: number; value: number }> = [];

    if (isPerformanceMetric && performanceMetrics) {
      data = performanceMetrics.map((metric: TrialPerformanceModel) => {
        let value = 0;
        switch (selectedMetric) {
          case 'roi':
            value = metric.roi;
            break;
          case 'net_profit':
            value = metric.net_profit;
            break;
          case 'portfolio_value':
            value = metric.portfolio_value;
            break;
        }
        return {
          timestamp: metric.timestamp, // Already in milliseconds
          value,
        };
      });
    } else if (!isPerformanceMetric && operationsMetrics) {
      data = operationsMetrics.map((metric: TrialOperationsModel) => {
        let value = 0;
        switch (selectedMetric) {
          case 'total_filled_orders':
            value = metric.total_filled_orders;
            break;
          case 'total_completed_transfers':
            value = metric.total_completed_transfers;
            break;
          case 'total_fees_paid':
            value = metric.total_fees_paid;
            break;
          case 'total_risk_management_pnl_guardrail_orders':
            value = metric.total_risk_management_pnl_guardrail_orders;
            break;
          case 'total_risk_management_exposure_guardrail_orders':
            value = metric.total_risk_management_exposure_guardrail_orders;
            break;
          case 'total_rebalancing_transfers':
            value = metric.total_rebalancing_transfers;
            break;
        }
        return {
          timestamp: metric.timestamp, // Already in milliseconds
          value,
        };
      });
    }

    if (data.length === 0) return [];

    return [
      {
        data,
        label: selectedMetricOption?.label || selectedMetric,
        color: '#3b82f6', // blue
      },
    ];
  }, [
    performanceMetrics,
    operationsMetrics,
    selectedMetric,
    isPerformanceMetric,
    selectedMetricOption,
    trialStatus,
  ]);

  // Format functions based on metric type
  const formatDate = (timestamp: number) => {
    return new Date(timestamp).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const formatValue = (value: number) => {
    switch (selectedMetric) {
      case 'roi':
        // ROI might be a decimal (0.05 = 5%) or already a percentage (5 = 5%)
        const percentage = value < 1 && value > -1 ? value * 100 : value;
        return `${percentage.toFixed(2)}%`;
      case 'net_profit':
      case 'portfolio_value':
      case 'total_fees_paid':
        return new Intl.NumberFormat('en-US', {
          style: 'currency',
          currency: 'USD',
          minimumFractionDigits: 2,
          maximumFractionDigits: 2,
        }).format(value);
      default:
        // For counts (orders, transfers, etc.)
        return value.toLocaleString('en-US');
    }
  };

  // Check if trial status allows metrics display
  if (trialStatus.toLowerCase() !== 'success') {
    return (
      <div className="bg-yellow-50 border border-yellow-100 rounded-md p-4">
        <p className="text-yellow-800">
          Cannot show metrics. Please check the Logs and Stack Trace tabs.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Metric Selector */}
      <div className="flex items-center gap-4">
        <label htmlFor="metric-select" className="text-sm font-medium text-text">
          Select Metric:
        </label>
        <select
          id="metric-select"
          value={selectedMetric}
          onChange={(e) => setSelectedMetric(e.target.value as MetricType)}
          className="px-3 py-2 text-sm border border-surface-border rounded-md focus:outline-none focus:ring-2 focus:ring-accent focus:border-accent"
        >
          <optgroup label="Performance Metrics">
            {METRIC_OPTIONS.filter((opt) => opt.category === 'performance').map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </optgroup>
          <optgroup label="Operations Metrics">
            {METRIC_OPTIONS.filter((opt) => opt.category === 'operations').map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </optgroup>
        </select>
      </div>

      {/* Chart Area */}
      {isLoading ? (
        <div className="flex items-center justify-center min-h-[400px]">
          <Loading text="Loading metrics..." />
        </div>
      ) : error ? (
        <div className="bg-red-50 border border-red-100 rounded-md p-4">
          <p className="text-red-800">
            Error loading metrics: {error?.message || 'Unknown error'}
          </p>
        </div>
      ) : timeSeries.length === 0 || timeSeries[0].data.length === 0 ? (
        <div className="flex items-center justify-center min-h-[400px]">
          <p className="text-text-muted">No metrics data available for this trial.</p>
        </div>
      ) : (
        <div className="bg-white border border-surface-border rounded-lg shadow-sm p-6">
          <TimeSeriesChart
            series={timeSeries}
            height={400}
            formatDate={formatDate}
            formatValue={formatValue}
          />
        </div>
      )}
    </div>
  );
};
