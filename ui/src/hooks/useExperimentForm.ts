'use client';

import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { runExperiment } from '../services/experiments';
import { ExperimentConfig } from '../types/api-types';

const initialFormState: ExperimentConfig = {
  experiment: {
    id: 'my_experiment2',
    number_of_trials: 5,
  },
  strategy: {
    module: 'strategies_implementation.example_strategy',
    name: 'ExampleStrategy',
    parameters: {
      lookback_periods: [1, 10, 20, 30, 40],
    },
  },
  trading: {
    exchanges: ['binance', 'bitfinex'],
    pairs: ['BTC/USDT', 'ETH/USDT'],
    initial_investment: {
      binance: {
        USDT: 10000000.0,
        BTC: 10.0,
        ETH: 100.0,
      },
      bitfinex: {
        USDT: 10000000.0,
        BTC: 10.0,
        ETH: 10.0,
      },
    },
  },
  time: {
    start: '2025-03-12T00:00:00Z',
    end: '2025-03-12T10:00:00Z',
    candle_interval: '1m',
    backtesting_cycle_window: 2400000,
  },
  system: {
    max_backtesting_cycles: 20,
  },
  data: {
    data_consistency_margin: 0.1,
  },
};

export const useExperimentForm = () => {
  const [formData, setFormData] = useState<ExperimentConfig>(initialFormState);

  const mutation = useMutation({
    mutationFn: runExperiment,
    onSuccess: () => {
      // Reset form on success
      setFormData(initialFormState);
    },
  });

  const updateExperimentField = (field: string, value: string | number) => {
    setFormData(prev => ({
      ...prev,
      experiment: {
        ...prev.experiment,
        [field]: value,
      },
    }));
  };

  const updateStrategyField = (field: string, value: string | Record<string, number[]>) => {
    setFormData(prev => ({
      ...prev,
      strategy: {
        ...prev.strategy,
        [field]: value,
      },
    }));
  };

  const updateTradingField = (field: string, value: string[] | Record<string, Record<string, number>>) => {
    setFormData(prev => ({
      ...prev,
      trading: {
        ...prev.trading,
        [field]: value,
      },
    }));
  };

  const updateTimeField = (field: string, value: string | number) => {
    setFormData(prev => ({
      ...prev,
      time: {
        ...prev.time,
        [field]: value,
      },
    }));
  };

  const updateSystemField = (field: string, value: number) => {
    setFormData(prev => ({
      ...prev,
      system: {
        ...prev.system,
        [field]: value,
      },
    }));
  };

  const updateDataField = (field: string, value: number) => {
    setFormData(prev => ({
      ...prev,
      data: {
        ...prev.data,
        [field]: value,
      },
    }));
  };

  const submitForm = () => {
    mutation.mutate(formData);
  };

  return {
    formData,
    updateExperimentField,
    updateStrategyField,
    updateTradingField,
    updateTimeField,
    updateSystemField,
    updateDataField,
    submitForm,
    isSubmitting: mutation.isPending,
    isSuccess: mutation.isSuccess,
    error: mutation.error?.message,
  };
};
