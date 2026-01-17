'use client';

import React, { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getTrialLogs } from '@/services/trials';
import { Loading } from '@/components/ui/Loading';

interface TrialLogsTabProps {
  trialId: string;
}

interface LogLine {
  text: string;
  level: 'error' | 'warning' | 'info' | 'default';
}

export const TrialLogsTab: React.FC<TrialLogsTabProps> = ({ trialId }) => {
  const {
    data: logsData,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['trial-logs', trialId],
    queryFn: () => getTrialLogs(trialId),
  });

  // Parse logs and apply color coding
  const logLines = useMemo(() => {
    if (!logsData?.logs) return [];

    const lines = logsData.logs.split('\n');
    return lines.map((line: string): LogLine => {
      const upperLine = line.toUpperCase();

      // Check for error patterns (case-insensitive)
      if (
        upperLine.includes('ERROR') ||
        upperLine.includes('EXCEPTION') ||
        upperLine.includes('FAILED') ||
        upperLine.includes('FAILURE') ||
        /^ERROR/i.test(line.trim()) ||
        /^\[ERROR\]/i.test(line.trim())
      ) {
        return { text: line, level: 'error' };
      }

      // Check for warning patterns
      if (
        upperLine.includes('WARNING') ||
        upperLine.includes('WARN') ||
        /^WARNING/i.test(line.trim()) ||
        /^\[WARNING\]/i.test(line.trim()) ||
        /^\[WARN\]/i.test(line.trim())
      ) {
        return { text: line, level: 'warning' };
      }

      // Check for info patterns
      if (
        upperLine.includes('INFO') ||
        /^INFO/i.test(line.trim()) ||
        /^\[INFO\]/i.test(line.trim())
      ) {
        return { text: line, level: 'info' };
      }

      // Default
      return { text: line, level: 'default' };
    });
  }, [logsData]);

  const getLineColorClass = (level: LogLine['level']) => {
    switch (level) {
      case 'error':
        return 'text-red-400';
      case 'warning':
        return 'text-yellow-400';
      case 'info':
        return 'text-gray-300';
      default:
        return 'text-gray-200';
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loading text="Loading logs..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <p className="text-red-800">
          Error loading logs: {error?.message || 'Unknown error'}
        </p>
      </div>
    );
  }

  if (!logsData?.logs || logLines.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <p className="text-gray-600">No logs available for this trial.</p>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 rounded-lg border border-gray-700 overflow-hidden">
      <div
        className="p-4 font-mono text-sm overflow-auto"
        style={{
          maxHeight: '600px',
          minHeight: '400px',
          whiteSpace: 'pre-wrap',
          wordBreak: 'break-word',
        }}
      >
        {logLines.map((line, index) => (
          <div
            key={index}
            className={getLineColorClass(line.level)}
          >
            {line.text || ' '}
          </div>
        ))}
      </div>
    </div>
  );
};
