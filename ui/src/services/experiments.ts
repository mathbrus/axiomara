import apiClient from '@/services/api';
import {
  ExperimentsModel,
  TrialsModel,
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

/** Create a new experiment. Body must match API flat config (see api/experiments/requests_models.py). */
export const createExperiment = async (
  config: Record<string, unknown>
): Promise<{ status: string }> => {
  const response = await apiClient.post<{ status: string }>('/api/experiments/', config);
  return response.data;
};
