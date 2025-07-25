'use client';

import React from 'react';
import { StrategyTableRow } from '@/components/strategy/StrategyTableRow';
import { useStrategies } from '@/hooks/useStrategies';

export const StrategyList: React.FC = () => {
  const { strategies, loading, error } = useStrategies();

  return (
    <div className="space-y-6">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Available Strategies</h2>
      </div>

      <div className="bg-white border border-gray-200 rounded-lg shadow-sm overflow-hidden">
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
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Strategy Name
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {strategies.map((strategyName) => (
                <StrategyTableRow key={strategyName} strategyName={strategyName} />
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
