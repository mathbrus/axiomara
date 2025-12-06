import apiClient from '@/services/api';
import {
  ExperimentsModel,
  TrialsModel,
  ExperimentConfig,
  TrialsRequest,
} from '@/types/api-types';

// Experiments
export const getExperiments = async (): Promise<ExperimentsModel[]> => {
  const response = await apiClient.get('/api/experiments/');
  return response.data;
};

export const getTrials = async (request: TrialsRequest): Promise<TrialsModel[]> => {
  const response = await apiClient.get(`/api/trials/${request.experiment_id}`);
  return response.data;
};

export const runExperiment = async (config: ExperimentConfig): Promise<{ success: boolean; message?: string }> => {
  const response = await apiClient.post('/api/run-experiment', config);
  return response.data;
};
