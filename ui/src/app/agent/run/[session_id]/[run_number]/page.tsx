'use client';

import React, { useState } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getAgentSessionMetadata } from '@/services/agent';
import { Button } from '@/components/ui/Button';
import { Loading } from '@/components/ui/Loading';
import { RunFinalStrategyTab } from '@/components/agent/RunFinalStrategyTab';
import { RunLogsTab } from '@/components/agent/RunLogsTab';
import { RunMetadataTab } from '@/components/agent/RunMetadataTab';

type TabType = 'strategy' | 'logs' | 'metadata';

export default function AgentRunDetailPage() {
  const router = useRouter();
  const params = useParams();
  const sessionId = params.session_id as string;
  const runNumber = parseInt(params.run_number as string, 10);
  const [activeTab, setActiveTab] = useState<TabType>('strategy');

  // Fetch session metadata to find the specific run
  const {
    data: metadata,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['agent-session-metadata', sessionId],
    queryFn: () => getAgentSessionMetadata(sessionId),
    enabled: !!sessionId,
  });

  // Find the specific run from metadata
  const run = metadata?.runs?.find((r) => r.run_number === runNumber) || null;

  const handleBack = () => {
    router.push('/agent');
  };

  const tabs: Array<{ id: TabType; label: string; disabled?: boolean }> = [
    { id: 'strategy', label: 'Final Strategy' },
    { id: 'logs', label: 'Logs' },
    { id: 'metadata', label: 'Metadata & Prompts' },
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
          <h1 className="text-2xl font-bold text-text">Agent Run Details</h1>
          <p className="text-sm text-text-muted mt-1">
            Session ID: <span className="font-mono">{sessionId}</span>
            {run && (
              <>
                {' '}
                • Run Number: <span className="font-medium font-mono">{run.run_number}</span>
              </>
            )}
          </p>
        </div>
      </div>

      {/* Loading state */}
      {isLoading ? (
        <div className="bg-white border border-surface-border rounded-lg shadow-sm p-8">
          <Loading text="Loading run information..." />
        </div>
      ) : error ? (
        <div className="bg-white border border-surface-border rounded-lg shadow-sm p-8">
          <div className="bg-red-50 border border-red-100 rounded-md p-4">
            <p className="text-red-800">
              Error loading run information: {error?.message || 'Unknown error'}
            </p>
          </div>
        </div>
      ) : !run ? (
        <div className="bg-white border border-surface-border rounded-lg shadow-sm p-8">
          <div className="bg-red-50 border border-red-100 rounded-md p-4">
            <p className="text-red-800">Run not found</p>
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
                    onClick={() => !tab.disabled && setActiveTab(tab.id)}
                    disabled={tab.disabled}
                    className={`px-6 py-4 text-sm font-medium border-b-2 -mb-px rounded-none ${
                      activeTab === tab.id
                        ? 'border-accent text-accent'
                        : tab.disabled
                        ? 'border-transparent text-text-muted cursor-not-allowed'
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
              {activeTab === 'strategy' && <RunFinalStrategyTab run={run} />}
              {activeTab === 'logs' && <RunLogsTab sessionId={sessionId} run={run} />}
              {activeTab === 'metadata' && <RunMetadataTab run={run} />}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
