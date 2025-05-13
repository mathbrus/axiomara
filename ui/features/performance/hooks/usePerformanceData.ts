import { useState } from 'react';
import { fetchPerformance } from '@/services/api/endpoints';
import { PerformanceData } from '@/types/api.types';

export interface UsePerformanceDataReturn {
  chartData: PerformanceData[] | null;
  isLoading: boolean;
  error: string | null;
  fetchData: (trialId: string) => Promise<void>;
}

export const usePerformanceData = (): UsePerformanceDataReturn => {
  const [chartData, setChartData] = useState<PerformanceData[] | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async (trialId: string): Promise<void> => {
    if (!trialId) {
      setError('Trial ID is required');
      return;
    }
    
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetchPerformance({ trial_id: trialId });
      setChartData(response.data);
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Failed to fetch Performance data');
      setChartData(null);
    } finally {
      setIsLoading(false);
    }
  };

  return { chartData, isLoading, error, fetchData };
}; 