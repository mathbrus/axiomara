import { apiClient } from './client';
import { OHLCVParams, PerformanceParams } from '@/types/api.types';

export const fetchOHLCV = async (params: OHLCVParams) => {
  return apiClient.get('api/ohlcv/', { params });
};

export const fetchPerformance = async (params: PerformanceParams) => {
  return apiClient.get(`api/performance/${params.trial_id}`);
};

export const fetchAvailableOHLCV = async () => {
  return apiClient.get('api/available/ohlcv/');
};

export const fetchAvailableExperiments = async () => {
  return apiClient.get('api/available/experiments/');
};

export const fetchAvailableTrials = async (experimentId: string) => {
  return apiClient.get(`api/available/trials/${experimentId}`);
}; 