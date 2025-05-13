import { useState, useEffect } from 'react';
import { OHLCVAvailability, ApiError } from '@/types';
import { fetchAvailableOHLCV } from '@/services/api/endpoints';

export const useAvailableData = () => {
  const [availableOHLCV, setAvailableOHLCV] = useState<OHLCVAvailability | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  useEffect(() => {
    const loadData = async () => {
      try {
        setIsLoading(true);
        const response = await fetchAvailableOHLCV();
        setAvailableOHLCV(response.data);
        setError(null);
      } catch (err) {
        setError({
          message: err instanceof Error ? err.message : 'Failed to load available data',
        });
      } finally {
        setIsLoading(false);
      }
    };

    loadData();
  }, []);

  return { availableOHLCV, isLoading, error };
}; 