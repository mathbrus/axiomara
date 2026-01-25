'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getAgentSessionMetadata } from '@/services/agent';
import { Loading } from '@/components/ui/Loading';

interface RunsListProps {
  sessionId: string;
}

export const RunsList: React.FC<RunsListProps> = ({ sessionId }) => {
  const router = useRouter();
  const {
    data: metadata,
    isLoading: loading,
    error,
  } = useQuery({
    queryKey: ['agent-session-metadata', sessionId],
    queryFn: () => getAgentSessionMetadata(sessionId),
    enabled: !!sessionId,
  });

  const handleRowClick = (runNumber: number, completedAt: string | null) => {
    // Prevent navigation for incomplete runs
    if (!completedAt) {
      return;
    }
    router.push(`/agent/run/${sessionId}/${runNumber}`);
  };

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleString();
    } catch {
      return dateString;
    }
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
        <Loading text="Loading runs..." size="small" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="pl-8 pr-6 py-4">
        <div className="bg-red-50 border border-red-200 rounded-md p-3">
          <p className="text-red-800 text-sm">
            Error loading runs: {error?.message || 'Unknown error'}
          </p>
        </div>
      </div>
    );
  }

  if (!metadata || !metadata.runs || metadata.runs.length === 0) {
    return (
      <div className="pl-8 pr-6 py-4">
        <p className="text-sm text-gray-600">No runs found for this session.</p>
      </div>
    );
  }

  return (
    <div className="pl-8 pr-6 py-4">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-100">
            <tr>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                Run Number
              </th>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                LLM Model
              </th>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                Start Date
              </th>
              <th className="px-4 py-2 text-left text-xs font-medium text-gray-600 uppercase tracking-wider">
                Duration
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {metadata.runs.map((run) => {
              const isCompleted = !!run.completed_at;
              return (
                <tr
                  key={run.run_number}
                  onClick={() => handleRowClick(run.run_number, run.completed_at)}
                  className={`
                    transition-colors duration-150
                    ${isCompleted ? 'cursor-pointer hover:bg-gray-50' : 'cursor-not-allowed opacity-75'}
                  `}
                >
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                    {run.run_number}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                    {run.llm_config.model}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                    {formatDate(run.started_at)}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                    {formatDuration(run.duration_seconds)}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
