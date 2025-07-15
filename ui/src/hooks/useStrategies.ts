'use client';

import { useQuery } from '@tanstack/react-query';
import { getAvailableStrategies, getStrategyParameters } from '@/services/strategies';
import { StrategyName } from '@/types/api-types';

export const useStrategies = () => {
  const {
    data: strategies,
    isLoading: loading,
    error,
  } = useQuery({
    queryKey: ['strategies'],
    queryFn: getAvailableStrategies,
  });

  return {
    strategies: strategies || [],
    loading,
    error: error?.message,
  };
};

export const useStrategyParameters = (strategyName: StrategyName | null) => {
  const {
    data: strategyMetadata,
    isLoading: loading,
    error,
    refetch,
  } = useQuery({
    queryKey: ['strategy-parameters', strategyName],
    queryFn: () => getStrategyParameters(strategyName!),
    enabled: !!strategyName, // Only fetch when strategyName is provided
  });

  return {
    strategy: strategyMetadata,
    loading,
    error: error?.message,
    refetch,
  };
};
