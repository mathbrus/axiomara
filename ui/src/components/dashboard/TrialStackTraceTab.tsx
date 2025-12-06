'use client';

import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { getTrialTraceback } from '@/services/trials';
import { Loading } from '@/components/ui/Loading';

interface TrialStackTraceTabProps {
  trialId: string;
  trialStatus: string;
}

export const TrialStackTraceTab: React.FC<TrialStackTraceTabProps> = ({
  trialId,
  trialStatus,
}) => {
  const {
    data: tracebackData,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['trial-traceback', trialId],
    queryFn: () => getTrialTraceback(trialId),
    enabled: trialStatus.toLowerCase() !== 'success',
  });

  // If trial is successful, show message
  if (trialStatus.toLowerCase() === 'success') {
    return (
      <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
        <p className="text-blue-800">
          This trial completed successfully. No stack trace is available.
        </p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loading text="Loading stack trace..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <p className="text-red-800">
          Error loading stack trace: {error?.message || 'Unknown error'}
        </p>
      </div>
    );
  }

  // Handle null traceback (trial succeeded or no traceback available)
  if (!tracebackData || !tracebackData.traceback) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <p className="text-gray-600 mb-2">No stack trace available for this trial.</p>
          <p className="text-sm text-gray-500">
            The trial may have completed successfully or the traceback was not captured.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 rounded-lg border border-gray-700 overflow-hidden">
      <div
        className="p-4 font-mono text-sm overflow-auto text-red-400"
        style={{
          maxHeight: '600px',
          minHeight: '400px',
          whiteSpace: 'pre-wrap',
          wordBreak: 'break-word',
        }}
      >
        {tracebackData.traceback}
      </div>
    </div>
  );
};
