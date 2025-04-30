import { useState } from 'react';
import { fetchPerformance } from '@/services/api/endpoints';
import { PerformanceData } from '@/types/api.types';

export const usePerformanceData = () => {
  const [chartData, setChartData] = useState<PerformanceData[] | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async (
    selectedStrategy: string,
    selectedExperiment: string,
    selectedTrial: string
  ) => {
    if (!selectedStrategy || !selectedExperiment || !selectedTrial) return;
    
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetchPerformance({
        strategy_name: selectedStrategy,
        experiment_id: selectedExperiment,
        trial_id: selectedTrial
      });
      setChartData(response.data);
    } catch (error) {
      setError('Failed to fetch Performance data');
      setChartData(null);
    } finally {
      setIsLoading(false);
    }
  };

  return { chartData, isLoading, error, fetchData };
}; 