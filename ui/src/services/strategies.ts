import apiClient from '@/services/api';
import { Strategy } from '@/types/api-types';

export const getAvailableStrategies = async (): Promise<Strategy[]> => {
  try {
    const response = await apiClient.get('/api/available/strategies/');
    return response.data;
  } catch (error) {
    console.error('Failed to fetch available strategies:', error);
    throw new Error('Failed to fetch available strategies. Please try again later.');
  }
};
