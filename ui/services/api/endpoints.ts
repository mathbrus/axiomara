import { apiClient } from './client';
import { OHLCVParams, PerformanceParams } from '@/types/api.types';

export const fetchOHLCV = async (params: OHLCVParams) => {
  return apiClient.get('/ohlcv/', { params });
};

export const fetchPerformance = async (params: PerformanceParams) => {
  return apiClient.get('/performance/', { params });
};

export const fetchAvailableOHLCV = async () => {
  return apiClient.get('/available/ohlcv/');
};

export const fetchAvailablePerformance = async () => {
  return apiClient.get('/available/performance/');
}; 