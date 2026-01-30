import apiClient from '@/services/api';
import { StrategiesModel, StrategyCodeModel } from '@/types/api-types';

/**
 * Fetch all available strategies with their metadata.
 */
export const getStrategies = async (): Promise<StrategiesModel[]> => {
  const response = await apiClient.get('/api/strategies/');
  return response.data;
};

/**
 * Fetch the source code for a specific strategy.
 */
export const getStrategyCode = async (
  strategyName: string,
  strategyVersion: string
): Promise<StrategyCodeModel> => {
  const response = await apiClient.get(
    `/api/strategies/${encodeURIComponent(strategyName)}/${encodeURIComponent(strategyVersion)}`
  );
  return response.data;
};
