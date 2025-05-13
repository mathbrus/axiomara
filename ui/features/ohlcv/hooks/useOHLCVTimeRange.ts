import { useState, useCallback } from 'react';
import { apiClient } from '@/services/api/client';
import { OHLCVTimeRange } from '@/types';

export const useOHLCVTimeRange = () => {
  const [timeRange, setTimeRange] = useState<OHLCVTimeRange | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchTimeRange = useCallback(async (exchange: string, pair: string) => {
    if (!exchange || !pair) {
      setTimeRange(null);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await apiClient.get<OHLCVTimeRange>(`/api/ohlcv/timerange/`, {
        params: { exchange, pair }
      });
      setTimeRange(response.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch time range');
      setTimeRange(null);
    } finally {
      setIsLoading(false);
    }
  }, []);

  return {
    timeRange,
    isLoading,
    error,
    fetchTimeRange
  };
}; 