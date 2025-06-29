import apiClient from './api';
import {
  ExperimentsModel,
  TrialsModel,
  ExperimentConfig,
  OHLCVModel,
  OHLCVAvailability,
  OHLCVRequest,
} from '../types/api-types';

// Experiments
export const getExperiments = async (): Promise<ExperimentsModel[]> => {
  const response = await apiClient.get('/api/available/experiments/');
  return response.data;
};

export const getTrials = async (experimentId: string): Promise<TrialsModel[]> => {
  const response = await apiClient.get('/api/available/trials/', {
    params: { experiment_id: experimentId }
  });
  return response.data;
};

export const runExperiment = async (config: ExperimentConfig): Promise<{ success: boolean; message?: string }> => {
  const response = await apiClient.post('/api/run-experiment', config);
  return response.data;
};

// OHLCV Data
export const getOHLCV = async (params: OHLCVRequest): Promise<OHLCVModel[]> => {
  const response = await apiClient.get('/api/ohlcv/', { params });
  return response.data;
};

export const getAvailableOHLCV = async (): Promise<OHLCVAvailability> => {
  const response = await apiClient.get('/api/available/ohlcv/');
  return response.data;
};
