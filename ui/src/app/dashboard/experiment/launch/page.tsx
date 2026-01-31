'use client';

import React, { Suspense, useState, useEffect } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { getExperiments, createExperiment } from '@/services/experiments';
import { getStrategies } from '@/services/strategies';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Loading } from '@/components/ui/Loading';
import { TerminalOutput } from '@/components/shared/TerminalOutput';
import type { StrategiesModel } from '@/types/api-types';

const DEFAULT_EXPERIMENT_CONFIG: Record<string, unknown> = {
  number_of_trials: 1,
  strategy_name: '',
  strategy_version: '',
  strategy_parameters: {},
  trading_eac: [['binance', 'BTC']],
  benchmark_eac: ['binance', 'BTC'],
  since: '2024-01-01T00:00:00Z',
  until: '2024-01-01T00:20:00Z',
  candle_interval: '1m',
  portfolio_currency: 'USDT',
  initial_investment: { binance: 100000.0 },
  backtesting_cycle_window: 120000,
  max_backtesting_cycles: 50,
};

function toDefaultValue(v: unknown): string | number | boolean | null | undefined {
  if (v === undefined || v === null) return v;
  if (typeof v === 'string' || typeof v === 'number' || typeof v === 'boolean') return v;
  if (typeof v === 'object') return undefined;
  return undefined;
}

function buildStrategyParametersFromParameters(parameters: string): Record<string, unknown[]> {
  const result: Record<string, unknown[]> = {};
  if (!parameters || typeof parameters !== 'string' || parameters.trim() === '') return result;
  try {
    const parsed = JSON.parse(parameters) as unknown;
    if (parsed == null) return result;
    let rows: Array<{ name: string; default: string | number | boolean | null | undefined }> = [];
    if (Array.isArray(parsed)) {
      rows = parsed.map((item) => {
        if (item && typeof item === 'object' && !Array.isArray(item)) {
          const obj = item as Record<string, unknown>;
          const rawDefault = obj.default_value ?? obj.default;
          return {
            name: String(obj.name ?? obj.parameter_name ?? ''),
            default: toDefaultValue(rawDefault),
          };
        }
        return { name: String(item), default: undefined };
      });
    } else if (typeof parsed === 'object') {
      rows = Object.entries(parsed as Record<string, unknown>).map(([key, val]) => ({
        name: key,
        default: toDefaultValue(val),
      }));
    }
    for (const row of rows) {
      if (!row.name) continue;
      const val = row.default;
      if (val === undefined) continue;
      result[row.name] = [val];
    }
  } catch {
    // ignore parse errors
  }
  return result;
}

function LaunchExperimentContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const queryClient = useQueryClient();
  const experimentId = searchParams.get('experiment_id');
  const strategyName = searchParams.get('strategy_name');
  const strategyVersion = searchParams.get('strategy_version');

  const [configText, setConfigText] = useState<string>('');
  const [configInitialized, setConfigInitialized] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const {
    data: experiments,
    isLoading: loadingExperiments,
    error: experimentsError,
  } = useQuery({
    queryKey: ['experiments'],
    queryFn: getExperiments,
    enabled: !!experimentId,
  });

  const {
    data: strategies,
    isLoading: loadingStrategies,
  } = useQuery({
    queryKey: ['strategies'],
    queryFn: getStrategies,
    enabled: !!(strategyName && strategyVersion && !experimentId),
  });

  const experiment = experimentId
    ? experiments?.find((e) => e.id === experimentId) ?? null
    : null;

  const strategy: StrategiesModel | null =
    strategyName && strategyVersion
      ? strategies?.find((s) => s.name === strategyName && s.version === strategyVersion) ?? null
      : null;

  // Invalid entry: neither experiment_id nor both strategy params -> redirect to dashboard
  useEffect(() => {
    if (experimentId != null) return;
    if (strategyName && strategyVersion) return;
    router.replace('/dashboard');
  }, [experimentId, strategyName, strategyVersion, router]);

  // Two-way config initialization
  useEffect(() => {
    if (configInitialized) return;
    if (experimentId != null) {
      if (loadingExperiments) return;
      if (experiment?.config) {
        try {
          const parsed = JSON.parse(experiment.config) as Record<string, unknown>;
          setConfigText(JSON.stringify(parsed, null, 2));
        } catch {
          setConfigText(experiment.config);
        }
      } else if (experiment) {
        setConfigText('');
      }
      setConfigInitialized(true);
      return;
    }
    if (strategyName && strategyVersion) {
      if (loadingStrategies) return;
      if (strategy) {
        const template = { ...DEFAULT_EXPERIMENT_CONFIG };
        template.strategy_name = strategy.name;
        template.strategy_version = strategy.version;
        template.number_of_trials = 1;
        template.strategy_parameters = buildStrategyParametersFromParameters(strategy.parameters);
        setConfigText(JSON.stringify(template, null, 2));
      } else {
        setConfigText('');
      }
      setConfigInitialized(true);
      return;
    }
  }, [
    configInitialized,
    experimentId,
    experiment,
    loadingExperiments,
    strategyName,
    strategyVersion,
    strategy,
    loadingStrategies,
  ]);

  const handleBack = () => {
    router.push('/dashboard');
  };

  const handleLaunch = async () => {
    setSubmitError(null);
    let parsed: Record<string, unknown>;
    try {
      parsed = JSON.parse(configText) as Record<string, unknown>;
    } catch {
      setSubmitError('Invalid JSON');
      return;
    }
    if (typeof parsed !== 'object' || parsed === null) {
      setSubmitError('Invalid JSON');
      return;
    }
    setIsSubmitting(true);
    try {
      await createExperiment(parsed);
      await queryClient.invalidateQueries({ queryKey: ['experiments'] });
      router.push('/dashboard');
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : 'Failed to create experiment');
      setIsSubmitting(false);
    }
  };

  const handleAddTrial = () => {
    setSubmitError(null);
    let parsed: Record<string, unknown>;
    try {
      parsed = JSON.parse(configText) as Record<string, unknown>;
    } catch {
      setSubmitError('Invalid JSON – fix config before adding a trial');
      return;
    }
    if (typeof parsed !== 'object' || parsed === null) {
      setSubmitError('Invalid JSON – fix config before adding a trial');
      return;
    }
    const currentCount =
      typeof parsed.number_of_trials === 'number' ? parsed.number_of_trials : 1;
    const newCount = currentCount + 1;
    parsed.number_of_trials = newCount;

    const strategyParams = parsed.strategy_parameters as Record<string, unknown> | null | undefined;
    if (strategyParams != null && typeof strategyParams === 'object' && !Array.isArray(strategyParams)) {
      for (const key of Object.keys(strategyParams)) {
        const arr = strategyParams[key];
        if (!Array.isArray(arr)) continue;
        if (arr.length > 0) {
          const last = arr[arr.length - 1];
          strategyParams[key] = [...arr, last];
        }
      }
    }

    setConfigText(JSON.stringify(parsed, null, 2));
  };

  const subtitle =
    experimentId != null
      ? experiment
        ? `Based on experiment ${experiment.id}`
        : !loadingExperiments
          ? 'Experiment not found'
          : null
      : strategyName && strategyVersion
        ? strategy
          ? `From strategy ${strategyName} ${strategyVersion}`
          : !loadingStrategies
            ? 'Strategy not found'
            : null
        : null;

  if (experimentId && loadingExperiments) {
    return (
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Button onClick={handleBack} variant="ghost" className="flex items-center gap-2">
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 19l-7-7 7-7"
              />
            </svg>
            Back
          </Button>
        </div>
        <Card padding="large">
          <Loading text="Loading experiment..." />
        </Card>
      </div>
    );
  }

  if (experimentId && experimentsError) {
    return (
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Button onClick={handleBack} variant="ghost" className="flex items-center gap-2">
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 19l-7-7 7-7"
              />
            </svg>
            Back
          </Button>
        </div>
        <Card padding="large">
          <div className="bg-red-50 border border-red-100 rounded-md p-4">
            <p className="text-red-800">
              Error loading experiments: {experimentsError?.message ?? 'Unknown error'}
            </p>
          </div>
        </Card>
      </div>
    );
  }

  if (experimentId && !experiment && !loadingExperiments) {
    return (
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Button onClick={handleBack} variant="ghost" className="flex items-center gap-2">
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 19l-7-7 7-7"
              />
            </svg>
            Back
          </Button>
        </div>
        <Card padding="large">
          <div className="bg-red-50 border border-red-100 rounded-md p-4">
            <p className="text-red-800">Experiment not found.</p>
            <Button onClick={handleBack} variant="secondary" className="mt-3">
              Back to dashboard
            </Button>
          </div>
        </Card>
      </div>
    );
  }

  if (strategyName && strategyVersion && loadingStrategies) {
    return (
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Button onClick={handleBack} variant="ghost" className="flex items-center gap-2">
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 19l-7-7 7-7"
              />
            </svg>
            Back
          </Button>
        </div>
        <Card padding="large">
          <Loading text="Loading strategy..." />
        </Card>
      </div>
    );
  }

  if (strategyName && strategyVersion && !strategy && !loadingStrategies) {
    return (
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Button onClick={handleBack} variant="ghost" className="flex items-center gap-2">
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 19l-7-7 7-7"
              />
            </svg>
            Back
          </Button>
        </div>
        <Card padding="large">
          <div className="bg-red-50 border border-red-100 rounded-md p-4">
            <p className="text-red-800">Strategy not found.</p>
            <Button onClick={handleBack} variant="secondary" className="mt-3">
              Back to dashboard
            </Button>
          </div>
        </Card>
      </div>
    );
  }

  if (!experimentId && !(strategyName && strategyVersion)) {
    return null;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button onClick={handleBack} variant="ghost" className="flex items-center gap-2">
          <svg
            className="w-4 h-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M15 19l-7-7 7-7"
            />
          </svg>
          Back
        </Button>
        <div>
          <h1 className="text-2xl font-bold text-text">Launch experiment</h1>
          {subtitle != null && (
            <p className="text-sm text-text-muted mt-1">{subtitle}</p>
          )}
        </div>
      </div>

      <Card padding="medium">
        <div className="flex items-center justify-end gap-2 border-b border-secondary px-4 py-3">
          <Button onClick={handleAddTrial} variant="secondary" className="text-sm">
            Add trial
          </Button>
        </div>
        <TerminalOutput
          editable
          value={configText}
          onChange={setConfigText}
          variant="code"
        />
      </Card>

      <div className="space-y-4">
        {submitError && (
          <div className="bg-red-50 border border-red-100 rounded-md p-4">
            <p className="text-red-800">{submitError}</p>
          </div>
        )}
        <div className="flex justify-end">
          <Button
            onClick={handleLaunch}
            variant="primary"
            disabled={isSubmitting}
          >
            {isSubmitting ? 'Launching...' : 'Launch experiment'}
          </Button>
        </div>
      </div>
    </div>
  );
}

export default function LaunchExperimentPage() {
  return (
    <Suspense
      fallback={
        <div className="space-y-6">
          <div>
            <h1 className="text-2xl font-bold text-text">Launch experiment</h1>
            <p className="text-text-muted">Loading...</p>
          </div>
          <div className="animate-pulse">
            <Card padding="medium">
              <div className="h-64 bg-surface-border rounded" />
            </Card>
          </div>
        </div>
      }
    >
      <LaunchExperimentContent />
    </Suspense>
  );
}
