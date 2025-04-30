import { useState, useEffect } from 'react';
import { fetchAvailableOHLCV, fetchAvailablePerformance } from '@/services/api/endpoints';
import { OHLCVAvailability, PerformanceAvailability } from '@/types/api.types';

export const useAvailableData = () => {
  const [availableOHLCV, setAvailableOHLCV] = useState<OHLCVAvailability | null>(null);
  const [availablePerformance, setAvailablePerformance] = useState<PerformanceAvailability | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [ohlcvData, perfData] = await Promise.all([
          fetchAvailableOHLCV(),
          fetchAvailablePerformance()
        ]);
        setAvailableOHLCV(ohlcvData.data);
        setAvailablePerformance(perfData.data);
      } catch (error) {
        setError(error as Error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  return { availableOHLCV, availablePerformance, isLoading, error };
}; 