'use client';

import { useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import { useMutation, useQuery } from '@tanstack/react-query';
import { runExperiment } from '@/services/experiments';
import { getStrategies } from '@/services/strategies';
import { ExperimentConfig, StrategyParameter, InitialInvestmentConfig } from '@/types/api-types';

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
      exchanges: [], // Start with no exchanges selected
      pairs: [],     // Optionally, start with no pairs
      initial_investment: {}, // Start with no initial investment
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

export const useExperimentForm = (onSuccess?: () => void) => {
  const searchParams = useSearchParams();
  const strategyNameFromUrl = searchParams.get('strategy');

  const [formData, setFormData] = useState<ExperimentConfig>(() =>
    createInitialFormState(strategyNameFromUrl || undefined)
  );

  // Fetch strategies and parse parameters for the selected strategy by name
  const { data: strategyData, isLoading: strategyLoading } = useQuery({
    queryKey: ['strategies', strategyNameFromUrl],
    queryFn: async () => {
      if (!strategyNameFromUrl) return null;
      const strategies = await getStrategies();
      const strategy = strategies.find((s) => s.name === strategyNameFromUrl);
      if (!strategy?.parameters) return { parameters: [] as StrategyParameter[] };
      try {
        const parameters = JSON.parse(strategy.parameters) as StrategyParameter[];
        return { parameters: Array.isArray(parameters) ? parameters : [] };
      } catch {
        return { parameters: [] as StrategyParameter[] };
      }
    },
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



  const mutation = useMutation({
    mutationFn: runExperiment,
    onSuccess: () => {
      // Call the success callback instead of resetting form
      onSuccess?.();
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
    setFormData(prev => {
      const updated = {
        ...prev,
        experiment: {
          ...prev.experiment,
          [field]: value,
        },
      };

      // If we're updating number_of_trials, resize parameters immediately
      if (field === 'number_of_trials' && strategyData) {
        const newNumberOfTrials = Number(value);
        const updatedParameters: Record<string, ParameterValue> = {};

        strategyData.parameters.forEach((parameter: StrategyParameter) => {
          const currentValue = prev.strategy.parameters[parameter.name] || [];
          updatedParameters[parameter.name] = resizeParameterArray(
            currentValue,
            newNumberOfTrials,
            parameter
          );
        });

        updated.strategy = {
          ...updated.strategy,
          parameters: updatedParameters,
        };
      }

      return updated;
    });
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

  // Enhanced updateTradingField to handle dynamic pairs and initial_investment asset cleanup
  type TradingField = 'pairs' | 'exchanges' | 'initial_investment';
  const updateTradingField = (
    field: TradingField,
    value: string[] | Record<string, InitialInvestmentConfig>
  ) => {
    setFormData(prev => {
      if (field === 'pairs' && Array.isArray(value)) {
        // Extract unique assets from new pairs
        const assetSet = new Set<string>();
        value.forEach((pair) => {
          const [base, quote] = pair.split('/');
          if (base) assetSet.add(base.trim());
          if (quote) assetSet.add(quote.trim());
        });
        const assets = Array.from(assetSet);
        // Clean up initial_investment for each exchange
        const newInitialInvestment: Record<string, InitialInvestmentConfig> = {};
        Object.keys(prev.trading.initial_investment).forEach((exchange) => {
          const prevAssets = prev.trading.initial_investment[exchange] || {};
          newInitialInvestment[exchange] = {};
          assets.forEach(asset => {
            // Keep previous value if exists, else default to 0
            newInitialInvestment[exchange][asset] = prevAssets[asset] ?? 0;
          });
        });
        return {
          ...prev,
          trading: {
            ...prev.trading,
            pairs: value,
            initial_investment: newInitialInvestment,
          },
        };
      } else if (field === 'initial_investment' && typeof value === 'object') {
        return {
          ...prev,
          trading: {
            ...prev.trading,
            initial_investment: value as Record<string, InitialInvestmentConfig>,
          },
        };
      } else if (field === 'exchanges' && Array.isArray(value)) {
        // Only keep keys in initial_investment that match selected exchanges
        const selectedExchanges = value;
        const prevInitialInvestment = prev.trading.initial_investment || {};
        // Determine all assets currently in use (from pairs)
        const assetSet = new Set<string>();
        (prev.trading.pairs || []).forEach((pair) => {
          const [base, quote] = pair.split('/');
          if (base) assetSet.add(base.trim());
          if (quote) assetSet.add(quote.trim());
        });
        const assets = Array.from(assetSet);
        const newInitialInvestment: Record<string, InitialInvestmentConfig> = {};
        selectedExchanges.forEach(exchange => {
          if (prevInitialInvestment[exchange]) {
            // Keep only the assets in use
            newInitialInvestment[exchange] = {};
            assets.forEach(asset => {
              newInitialInvestment[exchange][asset] = prevInitialInvestment[exchange][asset] ?? 0;
            });
          } else {
            // New exchange: initialize all assets in use with 0
            newInitialInvestment[exchange] = {};
            assets.forEach(asset => {
              newInitialInvestment[exchange][asset] = 0;
            });
          }
        });
        // No leftover data for unselected exchanges
        return {
          ...prev,
          trading: {
            ...prev.trading,
            exchanges: selectedExchanges,
            initial_investment: newInitialInvestment,
          },
        };
      }
      // fallback
      return prev;
    });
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

  // Validation logic for trading pairs and initial balances
  const validateInitialBalances = (exchanges: string[], pairs: string[], initial_investment: Record<string, InitialInvestmentConfig>): string | null => {
    // Extract unique assets from pairs
    const assetSet = new Set<string>();
    pairs.forEach((pair) => {
      const [base, quote] = pair.split('/');
      if (base) assetSet.add(base.trim());
      if (quote) assetSet.add(quote.trim());
    });
    const assets = Array.from(assetSet);
    for (const exchange of exchanges) {
      const inv = initial_investment[exchange] || {};
      for (const asset of assets) {
        const v = inv[asset];
        if (v === undefined || v === null || (typeof v === 'string' && v === '')) {
          return `Initial balance for ${asset} on ${exchange} is required.`;
        }
      }
    }
    return null;
  };

  const validateForm = (): string | null => {
    const balanceError = validateInitialBalances(
      formData.trading.exchanges,
      formData.trading.pairs,
      formData.trading.initial_investment
    );
    if (balanceError) return balanceError;
    return null;
  };

  const [validationError, setValidationError] = useState<string | null>(null);

  const submitForm = () => {
    const error = validateForm();
    setValidationError(error);
    if (!error) {
      mutation.mutate(formData);
    }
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
    validationError,
    validateForm,
  };
};
