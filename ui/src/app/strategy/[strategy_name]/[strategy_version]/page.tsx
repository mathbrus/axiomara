'use client';

import React, { useState } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getStrategies } from '@/services/strategies';
import { Button } from '@/components/ui/Button';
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
        <Button onClick={handleBack} variant="ghost" className="flex items-center gap-2">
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
        </Button>
        <div>
          <h1 className="text-2xl font-bold text-text">Strategy Details</h1>
          <p className="text-sm text-text-muted mt-1">
            Strategy: <span className="font-mono">{strategyName}</span> • Version: <span className="font-mono">{strategyVersion}</span>
          </p>
        </div>
      </div>

      {/* Loading state */}
      {isLoading ? (
        <div className="bg-white border border-surface-border rounded-lg shadow-sm p-8">
          <Loading text="Loading strategy information..." />
        </div>
      ) : error ? (
        <div className="bg-white border border-surface-border rounded-lg shadow-sm p-8">
          <div className="bg-red-50 border border-red-100 rounded-md p-4">
            <p className="text-red-800">
              Error loading strategy information: {error?.message || 'Unknown error'}
            </p>
          </div>
        </div>
      ) : !strategy ? (
        <div className="bg-white border border-surface-border rounded-lg shadow-sm p-8">
          <div className="bg-red-50 border border-red-100 rounded-md p-4">
            <p className="text-red-800">Strategy not found</p>
          </div>
        </div>
      ) : (
        <>
          {/* Tabs */}
          <div className="bg-white border border-surface-border rounded-lg shadow-sm">
            <div className="border-b border-surface-border">
              <nav className="flex -mb-px" aria-label="Tabs">
                {tabs.map((tab) => (
                  <Button
                    key={tab.id}
                    variant="ghost"
                    onClick={() => setActiveTab(tab.id)}
                    className={`px-6 py-4 text-sm font-medium border-b-2 -mb-px rounded-none ${
                      activeTab === tab.id
                        ? 'border-accent text-accent'
                        : 'border-transparent text-text-muted hover:text-accent hover:border-surface-border'
                    }`}
                  >
                    {tab.label}
                  </Button>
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
