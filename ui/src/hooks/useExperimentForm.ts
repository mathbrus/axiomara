'use client';

import { useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import { useMutation, useQuery } from '@tanstack/react-query';
import { runExperiment } from '@/services/experiments';
import { getStrategyParameters } from '@/services/strategies';
import { ExperimentConfig, StrategyParameter } from '@/types/api-types';

// Type for parameter values - all parameters are now arrays
type ParameterValue = (string | number | boolean)[];

// Helper function to convert parameter value to the correct type
const convertParameterValue = (value: unknown, paramType: string): ParameterValue => {
  switch (paramType.toLowerCase()) {
    case 'number':
      return Array.isArray(value) ? value as number[] : [typeof value === 'number' ? value : parseFloat(String(value)) || 0];
    case 'string':
      return Array.isArray(value) ? value as string[] : [String(value)];
    case 'boolean':
      return Array.isArray(value) ? value as boolean[] : [typeof value === 'boolean' ? value : Boolean(value)];
    case 'array':
      return Array.isArray(value) ? value as (string | number | boolean)[] : [String(value)];
    default:
      return Array.isArray(value) ? value as string[] : [String(value)];
  }
};

// Helper function to get default value for a parameter
const getDefaultValue = (parameter: StrategyParameter): ParameterValue => {
  if (parameter.default_value !== null && parameter.default_value !== undefined) {
    return convertParameterValue(parameter.default_value, parameter.param_type);
  }

  // Return appropriate empty array based on type
  switch (parameter.param_type.toLowerCase()) {
    case 'number':
      return [];
    case 'string':
      return [];
    case 'boolean':
      return [];
    case 'array':
      return [];
    default:
      return [];
  }
};

// Helper function to resize parameter array to match new length
const resizeParameterArray = (value: ParameterValue, newLength: number, parameter: StrategyParameter): ParameterValue => {
  // Get the parameter's default value
  const parameterDefaultValue = parameter.default_value;

  // Convert default value to the correct type for this parameter
  const defaultValue = parameterDefaultValue !== null && parameterDefaultValue !== undefined
    ? convertParameterValue(parameterDefaultValue, parameter.param_type)[0]
    : (parameter.param_type.toLowerCase() === 'number' ? 0 :
       parameter.param_type.toLowerCase() === 'boolean' ? false : '');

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

// Helper function to validate parameter value
const validateParameterValue = (value: unknown, parameter: StrategyParameter, numberOfTrials: number): string | null => {
  // Check if required parameter is empty
  if (parameter.required) {
    if (value === null || value === undefined ||
        (Array.isArray(value) && value.length === 0)) {
      return `${parameter.name} is required`;
    }
  }

  // All parameters must be arrays
  if (!Array.isArray(value)) {
    return `${parameter.name} must be an array`;
  }

  // Check array length matches number of trials
  if (value.length !== numberOfTrials) {
    return `${parameter.name} must have exactly ${numberOfTrials} values (one for each trial)`;
  }

  // Type-specific validation for array elements
  switch (parameter.param_type.toLowerCase()) {
    case 'number':
      if (!value.every(item => typeof item === 'number' && !isNaN(item))) {
        return `${parameter.name} must contain only valid numbers`;
      }
      break;
    case 'string':
      if (!value.every(item => typeof item === 'string')) {
        return `${parameter.name} must contain only strings`;
      }
      break;
    case 'boolean':
      if (!value.every(item => typeof item === 'boolean')) {
        return `${parameter.name} must contain only boolean values`;
      }
      break;
    case 'array':
      // For array type, we accept mixed types but ensure all elements are valid
      if (!value.every(item => typeof item === 'string' || typeof item === 'number' || typeof item === 'boolean')) {
        return `${parameter.name} must contain only strings, numbers, or boolean values`;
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

      // Re-validate all parameters after resizing
      const errors: Record<string, string> = {};
      strategyData.parameters.forEach((parameter: StrategyParameter) => {
        const resizedValue = resizeParameterArray(
          formData.strategy.parameters[parameter.name] || [],
          newNumberOfTrials,
          parameter
        );
        const error = validateParameterValue(resizedValue, parameter, newNumberOfTrials);
        if (error) {
          errors[parameter.name] = error;
        }
      });

      setParameterErrors(errors);
    }
  }, [formData.experiment.number_of_trials, strategyData]);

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
        const error = validateParameterValue(value, parameter, Number(formData.experiment.number_of_trials));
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
      const error = validateParameterValue(value, parameter, Number(formData.experiment.number_of_trials));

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
