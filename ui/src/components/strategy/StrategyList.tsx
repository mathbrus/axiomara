'use client';

import React from 'react';
import { StrategyCard } from '@/components/strategy/StrategyCard';
import { useStrategies } from '@/hooks/useStrategies';

export const StrategyList: React.FC = () => {
  const { strategies, loading, error } = useStrategies();

  return (
    <div className="space-y-6">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Available Strategies</h2>
        <p className="text-gray-600">
          Browse and explore the available trading strategies. Click on any strategy to see detailed information.
        </p>
      </div>

      <div className="grid gap-6">
        {loading && (
          <div className="text-center text-gray-500 py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
            Loading strategies...
          </div>
        )}

        {error && (
          <div className="text-center text-red-500 py-8">
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="font-medium">Failed to load strategies</p>
              <p className="text-sm mt-1">{error}</p>
            </div>
          </div>
        )}

        {!loading && !error && strategies.length === 0 && (
          <div className="text-center text-gray-500 py-8">
            <p>No strategies available at the moment.</p>
          </div>
        )}

        {!loading && !error && strategies.length > 0 && (
          strategies.map((strategyName) => (
            <StrategyCard key={strategyName} strategyName={strategyName} />
          ))
        )}
      </div>
    </div>
  );
};
