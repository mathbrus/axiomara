'use client';

import React, { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getAgentLogs } from '@/services/agent';
import { RunMetadataModel } from '@/types/api-types';
import { Loading } from '@/components/ui/Loading';
import { TerminalOutput } from '@/components/shared/TerminalOutput';

interface RunLogsTabProps {
  sessionId: string;
  run: RunMetadataModel;
}

interface LogLine {
  text: string;
  level: 'error' | 'warning' | 'info' | 'default';
}

export const RunLogsTab: React.FC<RunLogsTabProps> = ({ sessionId, run }) => {
  const {
    data: logsData,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['agent-logs', sessionId],
    queryFn: () => getAgentLogs(sessionId),
    enabled: !!sessionId,
  });

  // Parse logs to extract run-specific section
  const runLogs = useMemo(() => {
    if (!logsData?.logs) return '';

    const lines = logsData.logs.split('\n');
    const startMarker = '[AGENT_RUN_START]';
    const completeMarker = '[AGENT_RUN_COMPLETE]';
    const targetRunNumber = run.run_number.toString();

    let inRun = false;
    const runLogLines: string[] = [];

    for (const line of lines) {
      if (line.includes(startMarker)) {
        // Extract run_number from the marker
        // Format: [AGENT_RUN_START] session_id;run_number;started_at;llm_config
        const parts = line.split(startMarker)[1]?.trim().split(';');
        if (parts && parts.length >= 2 && parts[1].trim() === targetRunNumber) {
          inRun = true;
          runLogLines.push(line);
        } else if (inRun) {
          // We're in a different run now, stop collecting
          break;
        }
      } else if (line.includes(completeMarker)) {
        // Extract run_number from the marker
        // Format: [AGENT_RUN_COMPLETE] session_id;run_number;...
        const parts = line.split(completeMarker)[1]?.trim().split(';');
        if (parts && parts.length >= 2 && parts[1].trim() === targetRunNumber) {
          runLogLines.push(line);
          break; // We found the end of our run
        } else if (inRun) {
          runLogLines.push(line);
        }
      } else if (inRun) {
        runLogLines.push(line);
      }
    }

    return runLogLines.join('\n');
  }, [logsData, run.run_number]);

  // Parse logs and apply color coding
  const logLines = useMemo(() => {
    if (!runLogs) return [];

    const lines = runLogs.split('\n');
    return lines.map((line: string): LogLine => {
      // Check for log level prefix first (e.g., [ERROR], [WARNING], [INFO])
      if (/\[ERROR\]/i.test(line)) {
        return { text: line, level: 'error' };
      }
      if (/\[WARNING\]/i.test(line) || /\[WARN\]/i.test(line)) {
        return { text: line, level: 'warning' };
      }
      if (/\[INFO\]/i.test(line)) {
        return { text: line, level: 'info' };
      }

      // For lines without log level prefix, check if they contain JSON with actual errors
      const jsonMatch = line.match(/\{[^}]*\}/);
      if (jsonMatch) {
        try {
          const jsonData = JSON.parse(jsonMatch[0]);
          // Check for actual error values in JSON
          if (jsonData.error && jsonData.error !== null && jsonData.error !== '') {
            return { text: line, level: 'error' };
          }
          if (jsonData.success === false || jsonData.status === 'failed') {
            return { text: line, level: 'error' };
          }
        } catch {
          // Not valid JSON, continue
        }
      }

      // Default
      return { text: line, level: 'default' };
    });
  }, [runLogs]);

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

  const terminalLines = useMemo(() => {
    return logLines.map((line) => ({
      text: line.text,
      className: getLineColorClass(line.level),
    }));
  }, [logLines]);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loading text="Loading logs..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-100 rounded-md p-4">
        <p className="text-red-800">
          Error loading logs: {error?.message || 'Unknown error'}
        </p>
      </div>
    );
  }

  if (!runLogs || logLines.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <p className="text-text-muted">No logs available for this run.</p>
      </div>
    );
  }

  return <TerminalOutput lines={terminalLines} variant="logs" />;
};
