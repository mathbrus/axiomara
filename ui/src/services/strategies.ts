import apiClient from '@/services/api';
import { StrategyMetadata, StrategyName } from '@/types/api-types';

export const getAvailableStrategies = async (): Promise<StrategyName[]> => {
  try {
    const response = await apiClient.get('/api/strategies/');
    return response.data;
  } catch (error) {
    console.error('Failed to fetch available strategies:', error);
    throw new Error('Failed to fetch available strategies. Please try again later.');
  }
};

export const getStrategyParameters = async (strategyName: StrategyName): Promise<StrategyMetadata> => {
  try {
    const response = await apiClient.get(`/api/strategies/${strategyName}/parameters`);
    return response.data;
  } catch (error) {
    console.error(`Failed to fetch parameters for strategy ${strategyName}:`, error);
    throw new Error(`Failed to fetch parameters for strategy ${strategyName}. Please try again later.`);
  }
};
