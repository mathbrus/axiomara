import apiClient from '@/services/api';
import { MasterMarketDataModel, CreateMarketDataObjectRequest } from '@/types/api-types';

export const getMarketData = async (): Promise<MasterMarketDataModel[]> => {
  const response = await apiClient.get('/api/market_data/');
  return response.data;
};

export const createMarketData = async (request: CreateMarketDataObjectRequest): Promise<{ status: string }> => {
  const response = await apiClient.post('/api/market_data/', request);
  return response.data;
};
