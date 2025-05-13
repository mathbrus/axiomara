import { useState, useEffect } from 'react';
import { fetchAvailableOHLCV, fetchAvailableExperiments } from '@/services/api/endpoints';
import { OHLCVAvailability } from '@/types/api.types';
import { Experiment } from './useExperiments';

export interface AvailableData {
  ohlcv: OHLCVAvailability | null;
  experiments: Experiment[] | null;
}

export const useAvailableData = () => {
  const [availableData, setAvailableData] = useState<AvailableData>({
    ohlcv: null,
    experiments: null
  });
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [ohlcvData, experimentsData] = await Promise.all([
          fetchAvailableOHLCV(),
          fetchAvailableExperiments()
        ]);
        setAvailableData({
          ohlcv: ohlcvData.data,
          experiments: experimentsData.data
        });
      } catch (error) {
        setError(error as Error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  return { availableData, isLoading, error };
}; 