import { useState } from 'react';
import { fetchOHLCV } from '@/services/api/endpoints';
import { OHLCVData } from '@/types/api.types';

export interface UseOHLCVDataReturn {
  chartData: OHLCVData[] | null;
  isLoading: boolean;
  error: string | null;
  fetchData: (params: {
    selectedExchange: string;
    selectedPair: string;
    startTimestamp: string;
    endTimestamp: string;
  }) => Promise<void>;
}

export const useOHLCVData = (): UseOHLCVDataReturn => {
  const [chartData, setChartData] = useState<OHLCVData[] | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async ({
    selectedExchange,
    selectedPair,
    startTimestamp,
    endTimestamp
  }: {
    selectedExchange: string;
    selectedPair: string;
    startTimestamp: string;
    endTimestamp: string;
  }): Promise<void> => {
    if (!selectedExchange || !selectedPair || !startTimestamp || !endTimestamp) {
      setError('All fields are required');
      return;
    }

    const start = parseInt(startTimestamp);
    const end = parseInt(endTimestamp);

    if (isNaN(start) || isNaN(end) || start >= end) {
      setError('Invalid timestamp range');
      return;
    }
    
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetchOHLCV({
        exchange: selectedExchange,
        pair: selectedPair,
        start,
        end
      });
      setChartData(response.data);
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Failed to fetch OHLCV data');
      setChartData(null);
    } finally {
      setIsLoading(false);
    }
  };

  return { chartData, isLoading, error, fetchData };
}; 