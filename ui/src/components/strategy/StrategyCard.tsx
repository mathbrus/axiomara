'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/Button';
import { StrategyCardProps } from '@/types/component-props';
import { useStrategyParameters } from '@/hooks/useStrategies';

export const StrategyCard: React.FC<StrategyCardProps> = ({ strategyName }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const router = useRouter();
  const { strategy, loading: paramsLoading, error: paramsError } = useStrategyParameters(
    isExpanded ? strategyName : null
  );

  const handleCreateExperiment = () => {
    router.push(`/experiment?strategy=${encodeURIComponent(strategyName)}`);
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg shadow-sm">
      <div className="p-6">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              {strategyName}
            </h3>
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
            {paramsLoading && (
              <div className="text-center text-gray-500 py-4">
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto mb-2"></div>
                Loading strategy parameters...
              </div>
            )}

            {paramsError && (
              <div className="text-center text-red-500 py-4">
                <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                  <p className="font-medium">Failed to load strategy parameters</p>
                  <p className="text-sm mt-1">{paramsError}</p>
                </div>
              </div>
            )}

            {!paramsLoading && !paramsError && strategy && (
              <>
                {/* Parameters */}
                <div>
                  <h4 className="text-md font-medium text-gray-900 mb-3">Parameters</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {strategy.parameters.map((parameter) => (
                      <div key={parameter.name} className="bg-white border border-gray-200 rounded-md p-3">
                        <div className="flex items-center justify-between mb-1">
                          <span className="font-medium text-gray-700 text-sm">{parameter.name}</span>
                          {parameter.required && (
                            <span className="text-xs bg-red-100 text-red-800 px-2 py-1 rounded-full">Required</span>
                          )}
                        </div>
                        <p className="text-gray-600 text-sm mb-2">{parameter.description}</p>
                        <div className="text-xs text-gray-500">
                          <span className="font-medium">Type:</span> {parameter.param_type}
                          {parameter.default_value !== null && (
                            <>
                              <br />
                              <span className="font-medium">Default:</span> {String(parameter.default_value)}
                            </>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Create Experiment Button */}
                <div>
                  <h4 className="text-md font-medium text-gray-900 mb-3">Create Experiment</h4>
                  <div className="bg-white border border-gray-200 rounded-md p-4">
                    <p className="text-sm text-gray-600 mb-4">
                      Ready to test this strategy? Create a new experiment with this strategy pre-selected.
                    </p>
                    <Button
                      onClick={handleCreateExperiment}
                      className="w-full"
                    >
                      Create Experiment with {strategyName}
                    </Button>
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
