'use client';

import { useQuery } from '@tanstack/react-query';
import { getAvailableStrategies } from '@/services/strategies';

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
