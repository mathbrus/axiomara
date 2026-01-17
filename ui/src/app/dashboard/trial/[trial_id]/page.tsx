'use client';

import React, { useState } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getExperiments } from '@/services/experiments';
import { getTrialsForExperiment } from '@/services/trials';
import { TrialsModel } from '@/types/api-types';
import { Loading } from '@/components/ui/Loading';
import { TrialMetricsTab } from '@/components/dashboard/TrialMetricsTab';
import { TrialLogsTab } from '@/components/dashboard/TrialLogsTab';
import { TrialStackTraceTab } from '@/components/dashboard/TrialStackTraceTab';

type TabType = 'metrics' | 'logs' | 'stack-trace' | 'config';

export default function TrialDetailPage() {
  const router = useRouter();
  const params = useParams();
  const trialId = params.trial_id as string;
  const [activeTab, setActiveTab] = useState<TabType>('metrics');

  // Fetch all experiments to find which experiment this trial belongs to
  const {
    data: experiments,
    isLoading: experimentsLoading,
  } = useQuery({
    queryKey: ['experiments'],
    queryFn: getExperiments,
  });

  // Fetch trials for all experiments to find the trial
  // Note: This is a simplified approach. In production, you might want a direct endpoint to get a trial by ID
  const trialQueries = useQuery({
    queryKey: ['trial-detail', trialId],
    queryFn: async () => {
      if (!experiments) return null;
      // Fetch trials for all experiments in parallel to find the one with matching trial_id
      const allTrialsPromises = experiments.map((exp) =>
        getTrialsForExperiment(exp.id).catch(() => [] as TrialsModel[])
      );
      const allTrialsArrays = await Promise.all(allTrialsPromises);
      const allTrials = allTrialsArrays.flat();
      return allTrials.find((t) => t.id === trialId) || null;
    },
    enabled: !!experiments && experiments.length > 0,
  });

  const trial = trialQueries.data;
  const isLoading = experimentsLoading || trialQueries.isLoading;

  const handleBack = () => {
    router.push('/dashboard');
  };

  // Determine if stack trace tab should be disabled (only for successful trials)
  const isStackTraceDisabled = trial?.status.toLowerCase() === 'success';

  const tabs: Array<{ id: TabType; label: string; disabled?: boolean }> = [
    { id: 'metrics', label: 'Metrics' },
    { id: 'logs', label: 'Logs' },
    { id: 'stack-trace', label: 'Stack Trace', disabled: isStackTraceDisabled },
    { id: 'config', label: 'Config', disabled: true },
  ];

  // If stack trace tab is active but should be disabled, switch to metrics
  React.useEffect(() => {
    if (activeTab === 'stack-trace' && isStackTraceDisabled) {
      setActiveTab('metrics');
    }
  }, [isStackTraceDisabled, activeTab]);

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
          <h1 className="text-2xl font-bold text-gray-900">Trial Details</h1>
          <p className="text-sm text-gray-600 mt-1">
            Trial ID: {trialId}
            {trial && (
              <>
                {' '}
                • Status: <span className="font-medium">{trial.status}</span>
              </>
            )}
          </p>
        </div>
      </div>

      {/* Loading state */}
      {isLoading ? (
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-8">
          <Loading text="Loading trial information..." />
        </div>
      ) : !trial ? (
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-8">
          <div className="bg-red-50 border border-red-200 rounded-md p-4">
            <p className="text-red-800">Trial not found</p>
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
                    onClick={() => !tab.disabled && setActiveTab(tab.id)}
                    disabled={tab.disabled}
                    className={`
                      px-6 py-4 text-sm font-medium border-b-2 transition-colors duration-150
                      ${
                        activeTab === tab.id
                          ? 'border-blue-500 text-blue-600'
                          : tab.disabled
                          ? 'border-transparent text-gray-400 cursor-not-allowed'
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
              {activeTab === 'metrics' && (
                trial ? (
                  <TrialMetricsTab trialId={trial.id} trialStatus={trial.status} />
                ) : (
                  <div className="text-gray-600">
                    <Loading text="Loading trial information..." />
                  </div>
                )
              )}
              {activeTab === 'logs' && (
                trial ? (
                  <TrialLogsTab trialId={trial.id} />
                ) : (
                  <div className="text-gray-600">
                    <Loading text="Loading trial information..." />
                  </div>
                )
              )}
              {activeTab === 'stack-trace' && (
                trial ? (
                  <TrialStackTraceTab trialId={trial.id} trialStatus={trial.status} />
                ) : (
                  <div className="text-gray-600">
                    <Loading text="Loading trial information..." />
                  </div>
                )
              )}
              {activeTab === 'config' && (
                <div className="text-gray-400 italic">
                  Config tab is disabled for now
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
