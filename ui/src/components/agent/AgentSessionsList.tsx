'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useQuery, useQueryClient, useMutation } from '@tanstack/react-query';
import { getAgentSessions, getAgentSessionMetadata, acceptAgentResult } from '@/services/agent';
import { AgentSessionsModel } from '@/types/api-types';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Loading } from '@/components/ui/Loading';
import { RunsList } from './RunsList';

interface SessionMetadataAndRunsProps {
  sessionId: string;
}

const SessionMetadataAndRuns: React.FC<SessionMetadataAndRunsProps> = ({ sessionId }) => {
  const {
    data: metadata,
    isLoading: loading,
    error,
  } = useQuery({
    queryKey: ['agent-session-metadata', sessionId],
    queryFn: () => getAgentSessionMetadata(sessionId),
    enabled: !!sessionId,
  });

  const formatNumber = (num: number): string => {
    return new Intl.NumberFormat('en-US').format(num);
  };

  const formatDuration = (seconds: number): string => {
    if (seconds < 60) {
      return `${seconds.toFixed(1)}s`;
    }
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    if (minutes < 60) {
      return `${minutes}m ${remainingSeconds.toFixed(0)}s`;
    }
    const hours = Math.floor(minutes / 60);
    const remainingMinutes = minutes % 60;
    return `${hours}h ${remainingMinutes}m ${remainingSeconds.toFixed(0)}s`;
  };

  if (loading) {
    return (
      <div className="pl-8 pr-6 py-4">
        <Loading text="Loading session metadata..." size="small" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="pl-8 pr-6 py-4">
        <div className="bg-red-50 border border-red-100 rounded-md p-3">
          <p className="text-red-800 text-sm">
            Error loading session metadata: {error?.message || 'Unknown error'}
          </p>
        </div>
      </div>
    );
  }

  if (!metadata) {
    return (
      <div className="pl-8 pr-6 py-4">
        <p className="text-sm text-text-muted">No metadata available for this session.</p>
      </div>
    );
  }

  return (
    <div className="pl-8 pr-6 py-4">
      {/* Session Metadata Section */}
      <div className="mb-6 bg-green-50 border border-green-100 rounded-lg p-3">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <div>
            <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Total Runs</p>
            <p className="text-sm font-medium text-text">{metadata.total_runs}</p>
          </div>
          <div>
            <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Total Tokens</p>
            <p className="text-sm font-medium text-text">{formatNumber(metadata.total_tokens)}</p>
          </div>
          <div>
            <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Input Tokens</p>
            <p className="text-sm font-medium text-text">{formatNumber(metadata.total_input_tokens)}</p>
          </div>
          <div>
            <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Output Tokens</p>
            <p className="text-sm font-medium text-text">{formatNumber(metadata.total_output_tokens)}</p>
          </div>
          <div>
            <p className="text-xs text-text-muted uppercase tracking-wider mb-1">LLM Calls</p>
            <p className="text-sm font-medium text-text">{formatNumber(metadata.total_llm_calls)}</p>
          </div>
          <div>
            <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Nodes Executed</p>
            <p className="text-sm font-medium text-text">{formatNumber(metadata.total_nodes_executed)}</p>
          </div>
          <div>
            <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Total Duration</p>
            <p className="text-sm font-medium text-text">{formatDuration(metadata.total_duration_seconds)}</p>
          </div>
          <div>
            <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Validation Attempts</p>
            <p className="text-sm font-medium text-text">{formatNumber(metadata.total_code_validation_attempts)}</p>
          </div>
        </div>
      </div>

      {/* Runs List Section */}
      <div>
        <RunsList sessionId={sessionId} />
      </div>
    </div>
  );
};

export const AgentSessionsList: React.FC = () => {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [expandedSessionId, setExpandedSessionId] = useState<string | null>(null);
  const [warningSessionId, setWarningSessionId] = useState<string | null>(null);
  const [acceptMessage, setAcceptMessage] = useState<{ sessionId: string; type: 'success' | 'error'; message: string } | null>(null);

  const {
    data: sessions,
    isLoading: loading,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: ['agent-sessions'],
    queryFn: getAgentSessions,
  });

  const acceptMutation = useMutation({
    mutationFn: acceptAgentResult,
    onSuccess: (_, sessionId) => {
      setAcceptMessage({
        sessionId,
        type: 'success',
        message: 'Strategy code accepted and inserted successfully!',
      });
      // Clear message after 5 seconds
      setTimeout(() => {
        setAcceptMessage(null);
      }, 5000);
      // Optionally refresh the sessions list
      queryClient.invalidateQueries({ queryKey: ['agent-sessions'] });
    },
    onError: (error: unknown, sessionId) => {
      let errorMessage = 'Failed to accept strategy code';

      // Handle AxiosError structure
      if (error && typeof error === 'object') {
        const axiosError = error as { response?: { data?: { detail?: string } }; message?: string };
        errorMessage =
          axiosError?.response?.data?.detail ||
          axiosError?.message ||
          errorMessage;
      } else if (error instanceof Error) {
        errorMessage = error.message;
      }

      setAcceptMessage({
        sessionId,
        type: 'error',
        message: errorMessage,
      });
      // Clear message after 5 seconds
      setTimeout(() => {
        setAcceptMessage(null);
      }, 5000);
    },
  });

  const handleRefresh = async () => {
    // Refetch the sessions list
    await refetch();
    // Invalidate all session metadata queries so they refetch when needed
    queryClient.invalidateQueries({ queryKey: ['agent-session-metadata'] });
  };

  const handleRowClick = (sessionId: string, status: string) => {
    // Prevent expansion for running sessions - metadata is not available until first run completes
    if (status.toLowerCase() === 'running') {
      setWarningSessionId(warningSessionId === sessionId ? null : sessionId);
      // Clear warning after 5 seconds
      setTimeout(() => {
        setWarningSessionId((current) => (current === sessionId ? null : current));
      }, 5000);
      return;
    }
    setWarningSessionId(null);
    setExpandedSessionId(expandedSessionId === sessionId ? null : sessionId);
  };

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleString();
    } catch {
      return dateString;
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white border border-surface-border rounded-lg shadow-sm overflow-hidden">
        {/* Header with refresh button - always visible */}
        <div className="flex items-center justify-between px-5 py-3 border-b border-surface-border">
          <div className="flex items-center gap-3">
            <h2 className="text-lg font-medium text-text">Sessions</h2>
          </div>
          <Button
            onClick={handleRefresh}
            disabled={isFetching}
            variant="ghost"
            className="p-2"
            title="Refresh agent sessions"
          >
            <svg
              className={`w-5 h-5 ${isFetching ? 'animate-spin' : ''}`}
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
              />
            </svg>
          </Button>
        </div>

        {/* Content area */}
        {loading ? (
          <div className="p-8">
            <Loading text="Loading agent sessions..." />
          </div>
        ) : error ? (
          <div className="p-4">
            <div className="bg-red-50 border border-red-100 rounded-md p-4">
              <p className="text-red-800">Error loading agent sessions: {error?.message || 'Unknown error'}</p>
            </div>
          </div>
        ) : !sessions || sessions.length === 0 ? (
          <div className="p-8 text-center">
            <p className="text-text-muted">No agent sessions found.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-surface-border">
              <thead className="bg-surface">
                <tr>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Session ID
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Number of Runs
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Created At
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Updated At
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Trial ID
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-surface-border">
                {sessions.map((session: AgentSessionsModel) => {
                  const isExpanded = expandedSessionId === session.id;
                  return (
                    <React.Fragment key={session.id}>
                      <tr
                        onClick={() => handleRowClick(session.id, session.status)}
                        className={`
                          transition-colors duration-150
                          ${session.status.toLowerCase() === 'running' ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'}
                          ${isExpanded ? 'bg-blue-50 hover:bg-blue-100' : 'hover:bg-surface'}
                        `}
                      >
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text font-mono">
                          {session.id}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          <Badge
                            variant="status"
                            status={session.status}
                            shimmer={session.status.toLowerCase() === 'running'}
                          />
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          {session.number_of_runs}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          {formatDate(session.created_at)}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          {formatDate(session.updated_at)}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text" onClick={(e) => e.stopPropagation()}>
                          {session.trial_id ? (
                            <Link
                              href={`/dashboard/trial/${session.trial_id}`}
                              className="text-accent hover:underline font-mono"
                            >
                              {session.trial_id}
                            </Link>
                          ) : (
                            'N/A'
                          )}
                        </td>
                        <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                          <div className="flex items-center gap-2">
                            <Button
                              onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                                e.stopPropagation();
                                router.push(`/agent/run?session_id=${encodeURIComponent(session.id)}`);
                              }}
                              variant="secondary"
                              className="px-3 py-1 text-xs"
                              title="Rerun agent for this session"
                            >
                              Rerun
                            </Button>
                            <Button
                              onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                                e.stopPropagation();
                                acceptMutation.mutate(session.id);
                              }}
                              disabled={acceptMutation.isPending}
                              variant="primary"
                              className="px-3 py-1 text-xs flex items-center gap-1"
                              title="Accept generated code as strategy"
                            >
                              {acceptMutation.isPending ? (
                                <>
                                  <svg
                                    className="w-3 h-3 animate-spin"
                                    fill="none"
                                    stroke="currentColor"
                                    viewBox="0 0 24 24"
                                    xmlns="http://www.w3.org/2000/svg"
                                  >
                                    <path
                                      strokeLinecap="round"
                                      strokeLinejoin="round"
                                      strokeWidth={2}
                                      d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                                    />
                                  </svg>
                                  Accepting...
                                </>
                              ) : (
                                'Accept'
                              )}
                            </Button>
                          </div>
                        </td>
                      </tr>
                      {/* Expanded metadata and runs sublist */}
                      {isExpanded && session.status.toLowerCase() !== 'running' && (
                        <tr>
                          <td colSpan={7} className="px-0 py-0 bg-surface">
                            <SessionMetadataAndRuns sessionId={session.id} />
                          </td>
                        </tr>
                      )}
                      {/* Warning message for running sessions */}
                      {warningSessionId === session.id && session.status.toLowerCase() === 'running' && (
                        <tr>
                          <td colSpan={7} className="px-5 py-3 bg-yellow-50">
                            <div className="bg-yellow-100 border border-yellow-100 rounded-md p-4">
                              <p className="text-yellow-800 text-sm">
                                <strong>Session is still running.</strong> Please refresh the sessions list and wait for the session to reach a success status before viewing metadata and runs.
                              </p>
                            </div>
                          </td>
                        </tr>
                      )}
                      {/* Accept message (success or error) */}
                      {acceptMessage && acceptMessage.sessionId === session.id && (
                        <tr>
                          <td colSpan={7} className="px-5 py-3">
                            <div
                              className={`border rounded-md p-4 ${
                                acceptMessage.type === 'success'
                                  ? 'bg-green-50 border border-green-100'
                                  : 'bg-red-50 border border-red-100'
                              }`}
                            >
                              <p
                                className={`text-sm ${
                                  acceptMessage.type === 'success'
                                    ? 'text-green-800'
                                    : 'text-red-800'
                                }`}
                              >
                                {acceptMessage.message}
                              </p>
                            </div>
                          </td>
                        </tr>
                      )}
                    </React.Fragment>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
