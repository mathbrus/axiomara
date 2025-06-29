'use client';

import React, { useState } from 'react';
import { Button } from '@/components/ui/Button';
import { Strategy } from '@/types/strategy-types';

interface StrategyCardProps {
  strategy: Strategy;
}

export const StrategyCard: React.FC<StrategyCardProps> = ({ strategy }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const getRiskColor = (risk: string) => {
    switch (risk.toLowerCase()) {
      case 'low':
        return 'bg-green-100 text-green-800';
      case 'medium':
        return 'bg-yellow-100 text-yellow-800';
      case 'high':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getComplexityColor = (complexity: string) => {
    switch (complexity.toLowerCase()) {
      case 'beginner':
        return 'bg-blue-100 text-blue-800';
      case 'intermediate':
        return 'bg-purple-100 text-purple-800';
      case 'advanced':
        return 'bg-orange-100 text-orange-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg shadow-sm">
      <div className="p-6">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              {strategy.name}
            </h3>
            <p className="text-gray-600 mb-3">
              {strategy.description}
            </p>

            <div className="flex flex-wrap gap-2 mb-4">
              <span className={`px-2 py-1 text-xs font-medium rounded-full ${getRiskColor(strategy.risk_level)}`}>
                Risk: {strategy.risk_level}
              </span>
              <span className={`px-2 py-1 text-xs font-medium rounded-full ${getComplexityColor(strategy.complexity)}`}>
                {strategy.complexity}
              </span>
              <span className="px-2 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-800">
                {strategy.category}
              </span>
            </div>
          </div>

          <Button
            onClick={() => setIsExpanded(!isExpanded)}
            variant="secondary"
            className="ml-4"
          >
            {isExpanded ? 'Hide Details' : 'Show Details'}
          </Button>
        </div>
      </div>

      {isExpanded && (
        <div className="border-t border-gray-200 bg-gray-50">
          <div className="p-6 space-y-6">
            {/* Technical Details */}
            <div>
              <h4 className="text-md font-medium text-gray-900 mb-3">Technical Details</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="font-medium text-gray-700">Module:</span>
                  <p className="text-gray-600 font-mono">{strategy.module}</p>
                </div>
                <div>
                  <span className="font-medium text-gray-700">Class Name:</span>
                  <p className="text-gray-600 font-mono">{strategy.className}</p>
                </div>
              </div>
            </div>

            {/* Parameters */}
            <div>
              <h4 className="text-md font-medium text-gray-900 mb-3">Parameters</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {Object.entries(strategy.parameters).map(([key, values]) => (
                  <div key={key} className="bg-white border border-gray-200 rounded-md p-3">
                    <span className="font-medium text-gray-700 text-sm">{key.replace(/_/g, ' ').toUpperCase()}:</span>
                    <p className="text-gray-600 text-sm mt-1">
                      {values.join(', ')}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            {/* Usage Instructions */}
            <div>
              <h4 className="text-md font-medium text-gray-900 mb-3">Usage</h4>
              <div className="bg-white border border-gray-200 rounded-md p-4">
                <p className="text-sm text-gray-600 mb-2">
                  To use this strategy in an experiment:
                </p>
                <ol className="text-sm text-gray-600 space-y-1 list-decimal list-inside">
                  <li>Go to the Experiment page</li>
                  <li>Set the Strategy Module to: <code className="bg-gray-100 px-1 rounded">{strategy.module}</code></li>
                  <li>Set the Strategy Name to: <code className="bg-gray-100 px-1 rounded">{strategy.className}</code></li>
                  <li>Configure the parameters as needed</li>
                  <li>Start your experiment</li>
                </ol>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
