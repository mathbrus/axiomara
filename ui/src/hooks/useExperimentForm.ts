'use client';

import { useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import { useMutation, useQuery } from '@tanstack/react-query';
import { runExperiment } from '@/services/experiments';
import { getStrategyParameters } from '@/services/strategies';
import { ExperimentConfig, StrategyParameter } from '@/types/api-types';

// Type for parameter values - all parameters are now arrays
type ParameterValue = (string | number | boolean)[];

// Helper function to get default value for a parameter
const getDefaultValue = (parameter: StrategyParameter): ParameterValue => {
  if (parameter.default_value !== null && parameter.default_value !== undefined) {
    // Convert default value to array format
    const defaultValue = parameter.default_value;
    if (Array.isArray(defaultValue)) {
      return defaultValue as ParameterValue;
    } else {
      // Convert single value to array
      return [String(defaultValue)];
    }
  }

  // Return empty array for all types
  return [];
};

// Helper function to resize parameter array to match new length
const resizeParameterArray = (value: ParameterValue, newLength: number, parameter: StrategyParameter): ParameterValue => {
  // Get the parameter's default value
  const parameterDefaultValue = parameter.default_value;

  // Convert default value to the correct type for this parameter
  let defaultValue: string | number | boolean;
  if (parameterDefaultValue !== null && parameterDefaultValue !== undefined) {
    if (Array.isArray(parameterDefaultValue)) {
      defaultValue = parameterDefaultValue[0] as string | number | boolean;
    } else {
      defaultValue = String(parameterDefaultValue);
    }
  } else {
    // Simple fallback defaults
    defaultValue = parameter.param_type.toLowerCase() === 'number' ? 0 :
                   parameter.param_type.toLowerCase() === 'boolean' ? false : '';
  }

  if (!Array.isArray(value)) {
    // If value is not an array, create a new array with the parameter's default value
    return Array.from({ length: newLength }, () => defaultValue);
  }

  const currentLength = value.length;

  if (currentLength === newLength) {
    return value; // No change needed
  }

  if (newLength > currentLength) {
    // Expand array - pad with the parameter's default value
    const padding = Array.from({ length: newLength - currentLength }, () => defaultValue);
    return [...value, ...padding];
  } else {
    // Shrink array - keep first N values
    return value.slice(0, newLength);
  }
};

const createInitialFormState = (strategyName?: string): ExperimentConfig => {
  // Generate a default experiment ID with timestamp
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
  const defaultExperimentId = `experiment_${timestamp}`;

  // Generate default start and end times (start: 1 day ago, end: now)
  const now = new Date();
  const oneDayAgo = new Date(now.getTime() - 24 * 60 * 60 * 1000);
  const defaultStartTime = oneDayAgo.toISOString();
  const defaultEndTime = now.toISOString();

  return {
    experiment: {
      id: defaultExperimentId,
      number_of_trials: 1,
    },
    strategy: {
      name: strategyName || '',
      parameters: {},
    },
    trading: {
      exchanges: ['binance'],
      pairs: ['BTC/USDT'],
      initial_investment: {
        binance: {
          USDT: 10000.0,
          BTC: 10.0,
          ETH: 10.0,
        },
        bitfinex: {
          USDT: 10000.0,
          BTC: 10.0,
          ETH: 10.0,
        },
      },
    },
    time: {
      start: defaultStartTime,
      end: defaultEndTime,
      candle_interval: '1h',
      backtesting_cycle_window: 3600000,
    },
    system: {
      max_backtesting_cycles: 10,
    },
    data: {
      data_consistency_margin: 0.1,
    },
  };
};

export const useExperimentForm = () => {
  const searchParams = useSearchParams();
  const strategyNameFromUrl = searchParams.get('strategy');

  const [formData, setFormData] = useState<ExperimentConfig>(() =>
    createInitialFormState(strategyNameFromUrl || undefined)
  );

  // Fetch strategy parameters if strategy name is provided
  const { data: strategyData, isLoading: strategyLoading } = useQuery({
    queryKey: ['strategy-parameters', strategyNameFromUrl],
    queryFn: () => strategyNameFromUrl ? getStrategyParameters(strategyNameFromUrl) : null,
    enabled: !!strategyNameFromUrl,
  });

  // Initialize parameter values when strategy data is loaded
  useEffect(() => {
    if (strategyData && strategyNameFromUrl) {
      const initialParameters: Record<string, ParameterValue> = {};

      // Initialize each parameter with its default value
      strategyData.parameters.forEach((parameter: StrategyParameter) => {
        initialParameters[parameter.name] = getDefaultValue(parameter);
      });

      setFormData(prev => ({
        ...prev,
        strategy: {
          name: strategyNameFromUrl,
          parameters: initialParameters,
        },
      }));
    }
  }, [strategyData, strategyNameFromUrl]);

  // Automatic parameter resizing when number of trials changes
  useEffect(() => {
    if (strategyData && Object.keys(formData.strategy.parameters).length > 0) {
      const newNumberOfTrials = Number(formData.experiment.number_of_trials);

      setFormData(prev => {
        const updatedParameters: Record<string, ParameterValue> = {};

        strategyData.parameters.forEach((parameter: StrategyParameter) => {
          const currentValue = prev.strategy.parameters[parameter.name] || [];
          updatedParameters[parameter.name] = resizeParameterArray(
            currentValue,
            newNumberOfTrials,
            parameter
          );
        });

        return {
          ...prev,
          strategy: {
            ...prev.strategy,
            parameters: updatedParameters,
          },
        };
      });
    }
  }, [formData.experiment.number_of_trials, strategyData]);

  const mutation = useMutation({
    mutationFn: runExperiment,
    onSuccess: () => {
      // Reset form on success
      setFormData(createInitialFormState());
    },
  });

  // Function to update individual strategy parameters
  const updateStrategyParameter = (parameterName: string, value: ParameterValue) => {
    setFormData(prev => ({
      ...prev,
      strategy: {
        ...prev.strategy,
        parameters: {
          ...prev.strategy.parameters,
          [parameterName]: value,
        },
      },
    }));
  };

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
    // Submit form data as-is, let backend handle validation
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
    updateStrategyParameter,
    submitForm,
    isSubmitting: mutation.isPending,
    isSuccess: mutation.isSuccess,
    error: mutation.error?.message,
    strategyLoading,
    strategyData,
  };
};
