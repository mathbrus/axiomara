'use client';

import React, { useState } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getStrategies } from '@/services/strategies';
import { Loading } from '@/components/ui/Loading';
import { StrategyCodeTab } from '@/components/strategy/StrategyCodeTab';
import { StrategyParametersTab } from '@/components/strategy/StrategyParametersTab';

type TabType = 'code' | 'parameters';

export default function StrategyDetailPage() {
  const router = useRouter();
  const params = useParams();
  const strategyName = params.strategy_name as string;
  const strategyVersion = params.strategy_version as string;
  const [activeTab, setActiveTab] = useState<TabType>('code');

  const {
    data: strategies,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['strategies'],
    queryFn: getStrategies,
  });

  const strategy = strategies?.find(
    (s) => s.name === strategyName && s.version === strategyVersion
  ) ?? null;

  const handleBack = () => {
    router.push('/strategy');
  };

  const tabs: Array<{ id: TabType; label: string }> = [
    { id: 'code', label: 'Code' },
    { id: 'parameters', label: 'Parameters' },
  ];

  return (
    <div className="space-y-6">
      {/* Header with Back button */}
      <div className="flex items-center gap-4">
        <button
          onClick={handleBack}
          className="flex items-center gap-2 px-3 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors duration-150"
        >
          <svg
            className="w-4 h-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M15 19l-7-7 7-7"
            />
          </svg>
          Back
        </button>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Strategy Details</h1>
          <p className="text-sm text-gray-600 mt-1">
            Strategy: {strategyName} • Version: {strategyVersion}
          </p>
        </div>
      </div>

      {/* Loading state */}
      {isLoading ? (
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-8">
          <Loading text="Loading strategy information..." />
        </div>
      ) : error ? (
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-8">
          <div className="bg-red-50 border border-red-200 rounded-md p-4">
            <p className="text-red-800">
              Error loading strategy information: {error?.message || 'Unknown error'}
            </p>
          </div>
        </div>
      ) : !strategy ? (
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-8">
          <div className="bg-red-50 border border-red-200 rounded-md p-4">
            <p className="text-red-800">Strategy not found</p>
          </div>
        </div>
      ) : (
        <>
          {/* Tabs */}
          <div className="bg-white border border-gray-200 rounded-lg shadow-sm">
            <div className="border-b border-gray-200">
              <nav className="flex -mb-px" aria-label="Tabs">
                {tabs.map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`
                      px-6 py-4 text-sm font-medium border-b-2 transition-colors duration-150
                      ${
                        activeTab === tab.id
                          ? 'border-blue-500 text-blue-600'
                          : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                      }
                    `}
                  >
                    {tab.label}
                  </button>
                ))}
              </nav>
            </div>

            {/* Tab Content */}
            <div className="p-6">
              {activeTab === 'code' && (
                <StrategyCodeTab
                  strategyName={strategy.name}
                  strategyVersion={strategy.version}
                />
              )}
              {activeTab === 'parameters' && (
                <StrategyParametersTab parameters={strategy.parameters} />
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
