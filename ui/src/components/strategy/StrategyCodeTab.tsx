'use client';

import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { getStrategyCode } from '@/services/strategies';
import { Loading } from '@/components/ui/Loading';
import { TerminalOutput } from '@/components/shared/TerminalOutput';

interface StrategyCodeTabProps {
  strategyName: string;
  strategyVersion: string;
}

export const StrategyCodeTab: React.FC<StrategyCodeTabProps> = ({
  strategyName,
  strategyVersion,
}) => {
  const { data, isLoading, error } = useQuery({
    queryKey: ['strategy-code', strategyName, strategyVersion],
    queryFn: () => getStrategyCode(strategyName, strategyVersion),
  });

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loading text="Loading strategy code..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="bg-red-50 border border-red-200 rounded-md p-4 w-full max-w-2xl">
          <p className="text-red-800">
            Error loading strategy code: {error?.message || 'Unknown error'}
          </p>
        </div>
      </div>
    );
  }

  if (!data?.code) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <p className="text-gray-600">No code available for this strategy.</p>
        </div>
      </div>
    );
  }

  return (
    <TerminalOutput
      content={data.code}
      variant="code"
      showCopy={true}
      title="Strategy Implementation"
    />
  );
};
