import apiClient from '@/services/api';
import {
  TrialsModel,
  TrialPerformanceModel,
  TrialOperationsModel,
  TrialLogsModel,
  TrialTracebackModel,
} from '@/types/api-types';

/**
 * Get all trials for a specific experiment.
 * @param experimentId - The unique identifier of the experiment
 * @returns Promise resolving to an array of trials
 */
export const getTrialsForExperiment = async (experimentId: string): Promise<TrialsModel[]> => {
  const response = await apiClient.get(`/api/trials/${experimentId}`);
  return response.data;
};

/**
 * Get performance metrics for a specific trial.
 * @param trialId - The unique identifier of the trial
 * @returns Promise resolving to an array of performance metrics over time
 */
export const getTrialPerformanceMetrics = async (trialId: string): Promise<TrialPerformanceModel[]> => {
  const response = await apiClient.get(`/api/trials/metrics/performance/${trialId}`);
  return response.data;
};

/**
 * Get operations metrics for a specific trial.
 * @param trialId - The unique identifier of the trial
 * @returns Promise resolving to an array of operations metrics over time
 */
export const getTrialOperationsMetrics = async (trialId: string): Promise<TrialOperationsModel[]> => {
  const response = await apiClient.get(`/api/trials/metrics/operations/${trialId}`);
  return response.data;
};

/**
 * Get logs for a specific trial.
 * @param trialId - The unique identifier of the trial
 * @returns Promise resolving to the trial logs
 */
export const getTrialLogs = async (trialId: string): Promise<TrialLogsModel> => {
  const response = await apiClient.get(`/api/trials/logs/${trialId}`);
  return response.data;
};

/**
 * Get traceback for a specific trial (if the trial failed).
 * @param trialId - The unique identifier of the trial
 * @returns Promise resolving to the trial traceback, or null if not available
 */
export const getTrialTraceback = async (trialId: string): Promise<TrialTracebackModel | null> => {
  const response = await apiClient.get(`/api/trials/traceback/${trialId}`);
  return response.data;
};
