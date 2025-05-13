import { apiClient } from './client';
import { OHLCVParams, PerformanceParams } from '@/types/api.types';

export const fetchOHLCV = async (params: OHLCVParams) => {
  return apiClient.get('api/ohlcv/', { params });
};

export const fetchPerformance = async (params: PerformanceParams) => {
  return apiClient.get('api/performance/', { params });
};

export const fetchAvailableOHLCV = async () => {
  return apiClient.get('api/available/ohlcv/');
};

export const fetchAvailablePerformance = async () => {
  return apiClient.get('api/available/performance/');
}; 