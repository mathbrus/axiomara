import apiClient from '@/services/api';
import {
  AgentSessionsModel,
  AgentRunRequest,
  AgentRunResponse,
  AgentAcceptResponse,
  AgentSessionMetadataModel,
  AgentLogsModel,
} from '@/types/api-types';

export const getAgentSessions = async (): Promise<AgentSessionsModel[]> => {
  const response = await apiClient.get('/api/agent/sessions/');
  return response.data;
};

export const getAgentSession = async (sessionId: string): Promise<AgentSessionsModel> => {
  const response = await apiClient.get(`/api/agent/sessions/${sessionId}`);
  return response.data;
};

export const runAgent = async (request: AgentRunRequest): Promise<AgentRunResponse> => {
  const response = await apiClient.post('/api/agent/run', request);
  return response.data;
};

export const acceptAgentResult = async (sessionId: string): Promise<AgentAcceptResponse> => {
  const response = await apiClient.post('/api/agent/accept', { session_id: sessionId });
  return response.data;
};

export const getAgentSessionMetadata = async (
  sessionId: string
): Promise<AgentSessionMetadataModel> => {
  const response = await apiClient.get(`/api/agent/metadata/${sessionId}`);
  return response.data;
};

export const getAgentLogs = async (sessionId: string): Promise<AgentLogsModel> => {
  const response = await apiClient.get(`/api/agent/logs/${sessionId}`);
  return response.data;
};
