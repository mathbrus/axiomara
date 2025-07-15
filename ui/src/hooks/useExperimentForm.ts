'use client';

import { useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import { useMutation, useQuery } from '@tanstack/react-query';
import { runExperiment } from '@/services/experiments';
import { getStrategyParameters } from '@/services/strategies';
import { ExperimentConfig, StrategyParameter } from '@/types/api-types';

// Type for parameter values
type ParameterValue = string | number | boolean | (string | number)[];

// Helper function to convert parameter value to the correct type
const convertParameterValue = (value: unknown, paramType: string): ParameterValue => {
  switch (paramType.toLowerCase()) {
    case 'number':
      return typeof value === 'number' ? value : parseFloat(String(value)) || 0;
    case 'string':
      return String(value);
    case 'boolean':
      return typeof value === 'boolean' ? value : Boolean(value);
    case 'array':
      return Array.isArray(value) ? value as (string | number)[] : [String(value)];
    default:
      return String(value);
  }
};

// Helper function to get default value for a parameter
const getDefaultValue = (parameter: StrategyParameter): ParameterValue => {
  if (parameter.default_value !== null && parameter.default_value !== undefined) {
    return convertParameterValue(parameter.default_value, parameter.param_type);
  }

  // Return appropriate empty value based on type
  switch (parameter.param_type.toLowerCase()) {
    case 'number':
      return 0;
    case 'string':
      return '';
    case 'boolean':
      return false;
    case 'array':
      return [];
    default:
      return '';
  }
};

// Helper function to validate parameter value
const validateParameterValue = (value: unknown, parameter: StrategyParameter): string | null => {
  // Check if required parameter is empty
  if (parameter.required) {
    if (value === null || value === undefined || value === '' ||
        (Array.isArray(value) && value.length === 0)) {
      return `${parameter.name} is required`;
    }
  }

  // Type-specific validation
  switch (parameter.param_type.toLowerCase()) {
    case 'number':
      if (typeof value !== 'number' || isNaN(value)) {
        return `${parameter.name} must be a valid number`;
      }
      break;
    case 'string':
      if (typeof value !== 'string') {
        return `${parameter.name} must be a string`;
      }
      break;
    case 'boolean':
      if (typeof value !== 'boolean') {
        return `${parameter.name} must be a boolean`;
      }
      break;
    case 'array':
      if (!Array.isArray(value)) {
        return `${parameter.name} must be an array`;
      }
      break;
  }

  return null;
};

const createInitialFormState = (strategyName?: string): ExperimentConfig => ({
  experiment: {
    id: '',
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
        BTC: 0.0,
        ETH: 0.0,
      },
      bitfinex: {
        USDT: 10000.0,
        BTC: 0.0,
        ETH: 0.0,
      },
    },
  },
  time: {
    start: '',
    end: '',
    candle_interval: '1h',
    backtesting_cycle_window: 3600000,
  },
  system: {
    max_backtesting_cycles: 10,
  },
  data: {
    data_consistency_margin: 0.1,
  },
});

export const useExperimentForm = () => {
  const searchParams = useSearchParams();
  const strategyNameFromUrl = searchParams.get('strategy');

  const [formData, setFormData] = useState<ExperimentConfig>(() =>
    createInitialFormState(strategyNameFromUrl || undefined)
  );

  const [parameterErrors, setParameterErrors] = useState<Record<string, string>>({});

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

      // Clear any existing parameter errors
      setParameterErrors({});
    }
  }, [strategyData, strategyNameFromUrl]);

  const mutation = useMutation({
    mutationFn: runExperiment,
    onSuccess: () => {
      // Reset form on success
      setFormData(createInitialFormState());
      setParameterErrors({});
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

    // Validate the parameter and update errors
    if (strategyData) {
      const parameter = strategyData.parameters.find(p => p.name === parameterName);
      if (parameter) {
        const error = validateParameterValue(value, parameter);
        setParameterErrors(prev => ({
          ...prev,
          [parameterName]: error || '',
        }));
      }
    }
  };

  // Function to validate all parameters
  const validateAllParameters = (): boolean => {
    if (!strategyData) return true;

    const errors: Record<string, string> = {};
    let hasErrors = false;

    strategyData.parameters.forEach((parameter: StrategyParameter) => {
      const value = formData.strategy.parameters[parameter.name];
      const error = validateParameterValue(value, parameter);

      if (error) {
        errors[parameter.name] = error;
        hasErrors = true;
      }
    });

    setParameterErrors(errors);
    return !hasErrors;
  };

  // Function to get parameter value with proper type conversion
  const getParameterValue = (parameterName: string): ParameterValue | null => {
    if (!strategyData) return null;

    const parameter = strategyData.parameters.find(p => p.name === parameterName);
    if (!parameter) return null;

    const value = formData.strategy.parameters[parameterName];
    return convertParameterValue(value, parameter.param_type);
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
    // Validate parameters before submission
    if (!validateAllParameters()) {
      return;
    }

    // Convert parameter values to proper types before submission
    const submissionData = {
      ...formData,
      strategy: {
        ...formData.strategy,
        parameters: Object.keys(formData.strategy.parameters).reduce((acc, paramName) => {
          const value = getParameterValue(paramName);
          if (value !== null) {
            acc[paramName] = value;
          }
          return acc;
        }, {} as Record<string, ParameterValue>),
      },
    };

    mutation.mutate(submissionData);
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
    validateAllParameters,
    getParameterValue,
    submitForm,
    isSubmitting: mutation.isPending,
    isSuccess: mutation.isSuccess,
    error: mutation.error?.message,
    strategyLoading,
    strategyData,
    parameterErrors,
  };
};
