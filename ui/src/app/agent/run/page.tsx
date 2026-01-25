'use client';

import React, { Suspense, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getAgentSession, runAgent } from '@/services/agent';
import { Button, Input } from '@/components/ui';
import { AgentRunRequest } from '@/types/api-types';

type AgentScenario = 'new_strategy' | 'existing_strategy';

const normalizeScenario = (value: string | null | undefined): AgentScenario | null => {
  if (value === 'new_strategy' || value === 'existing_strategy') return value;
  return null;
};

function AgentRunContent() {
  const searchParams = useSearchParams();
  const router = useRouter();

  const sessionId = searchParams.get('session_id');
  const scenarioParam = normalizeScenario(searchParams.get('scenario'));
  const trialId = searchParams.get('trial_id');
  const trialStatus = searchParams.get('trial_status');

  const [model, setModel] = useState<string>('gpt-5-nano');
  const [temperature, setTemperature] = useState<string>('0.2');
  const [investmentCommitteeInstructions, setInvestmentCommitteeInstructions] = useState<string>('');
  const [userInstructions, setUserInstructions] = useState<string>('');
  const [validationErrors, setValidationErrors] = useState<string[]>([]);

  const {
    data: session,
  } = useQuery({
    queryKey: ['agent-session', sessionId],
    queryFn: () => getAgentSession(sessionId as string),
    enabled: !!sessionId,
  });

  // If `session_id` is provided, we must use the session's scenario.
  const scenario = sessionId ? normalizeScenario(session?.scenario) : scenarioParam;

  const handleBack = () => {
    router.push('/agent');
  };

  const handleRun = () => {
    const errors: string[] = [];

    // Validation rules
    const trimmedModel = model.trim();
    if (!trimmedModel) {
      errors.push('Model is required.');
    }

    const temperatureNumber = Number(temperature);
    if (!Number.isFinite(temperatureNumber)) {
      errors.push('Temperature must be a valid number.');
    } else if (temperatureNumber < 0 || temperatureNumber > 2) {
      errors.push('Temperature must be between 0 and 2.');
    }

    const uiScenario = scenario; // derived: session.scenario when sessionId is present, else query param
    const trimmedUser = userInstructions.trim();
    const trimmedInvestmentCommittee = investmentCommitteeInstructions.trim();

    if (!sessionId && !uiScenario) {
      errors.push('Scenario is required (new_strategy or existing_strategy).');
    }

    if (sessionId) {
      if (!trimmedUser) {
        errors.push('User instructions are required when adding a run to an existing session.');
      }
    } else if (uiScenario === 'existing_strategy') {
      if (!trimmedUser) {
        errors.push('User instructions are required for existing_strategy runs.');
      }
    } else if (uiScenario === 'new_strategy') {
      if (!trimmedInvestmentCommittee && !trimmedUser) {
        errors.push('Provide either investment committee instructions or user instructions for the first new_strategy run.');
      }
    }

    setValidationErrors(errors);
    if (errors.length > 0) return;

    // Request body composition (must match backend rules)
    const request: AgentRunRequest = {
      llm_config: {
        model: trimmedModel,
        temperature: temperatureNumber,
      },
      user_instructions: trimmedUser ? trimmedUser : null,
    };

    if (sessionId) {
      request.session_id = sessionId;
      // Do NOT include scenario when session_id is provided (backend forbids it).
    } else {
      // New session: scenario is required here (validated above).
      request.scenario = uiScenario as AgentRunRequest['scenario'];

      if (uiScenario === 'existing_strategy' && trialId) {
        request.trial_id = trialId;
      }

      if (uiScenario === 'new_strategy') {
        request.investment_committee_instructions = trimmedInvestmentCommittee ? trimmedInvestmentCommittee : null;
      }
    }

    void runAgent(request).catch(() => {
      // Fire-and-forget: this page redirects immediately, so don't surface errors here.
    });
    router.push('/agent');
  };

  // Banner styling
  const trialStatusLower = (trialStatus || '').toLowerCase();
  const banner = (() => {
    if (scenario === 'new_strategy') {
      return {
        title: 'New Strategy',
        subtitle: sessionId ? `Existing session: ${sessionId}` : 'Start a new agent session to generate a new strategy.',
        className: 'bg-blue-50 border border-blue-200 text-blue-900',
      };
    }

    if (scenario === 'existing_strategy') {
      const colorClass =
        trialStatusLower === 'success'
          ? 'bg-green-50 border border-green-200 text-green-900'
          : trialStatusLower === 'failed'
            ? 'bg-red-50 border border-red-200 text-red-900'
            : 'bg-gray-50 border border-gray-200 text-gray-900';

      const subtitleParts = [
        trialId ? `Trial: ${trialId}` : null,
        sessionId ? `Existing session: ${sessionId}` : null,
      ].filter(Boolean);

      return {
        title: 'Existing Strategy',
        subtitle:
          subtitleParts.length > 0
            ? subtitleParts.join(' • ')
            : 'Start a new agent session to improve an existing strategy.',
        className: colorClass,
      };
    }

    return {
      title: 'Agent Run',
      subtitle: sessionId ? `Existing session: ${sessionId}` : 'Choose a scenario to begin.',
      className: 'bg-gray-50 border border-gray-200 text-gray-900',
    };
  })();

  // This route supports:
  // - New strategy new session: ?scenario=new_strategy
  // - Existing strategy new session: ?scenario=existing_strategy&trial_id=...&trial_status=...
  // - Existing session: ?session_id=...
  //
  // The route context is derived from query params and (optionally) a fetched session.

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
      </div>

      {/* Banner */}
      <div className={`rounded-lg p-6 ${banner.className}`}>
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold">{banner.title}</h1>
            <p className="mt-1 opacity-90">{banner.subtitle}</p>
          </div>
          {sessionId && (
            <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-white/60">
              Existing Session
            </span>
          )}
        </div>
      </div>

      {/* Run form */}
      <div className="space-y-6">
        {/* LLM Configuration */}
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-6">
          <h2 className="text-lg font-medium text-gray-900 mb-4">LLM Configuration</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Model <span className="text-red-500 ml-1">*</span>
              </label>
              <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="gpt-5-nano">gpt-5-nano</option>
                <option value="mock-model">mock-model</option>
              </select>
            </div>

            <Input
              type="number"
              label="Temperature"
              value={temperature}
              onChange={setTemperature}
              min={0}
              max={2}
              step={0.1}
            />
          </div>
        </div>

        {/* Instructions */}
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-6">
          <h2 className="text-lg font-medium text-gray-900 mb-4">Instructions</h2>

          <div className="space-y-4">
            {scenario === 'new_strategy' && !sessionId && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Investment committee instructions
                </label>
                <textarea
                  value={investmentCommitteeInstructions}
                  onChange={(e) => setInvestmentCommitteeInstructions(e.target.value)}
                  rows={5}
                  placeholder="Optional high-level constraints, objectives, and guardrails..."
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                />
              </div>
            )}

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                User instructions
              </label>
              <textarea
                value={userInstructions}
                onChange={(e) => setUserInstructions(e.target.value)}
                rows={6}
                placeholder="Describe what you want the agent to do..."
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
          </div>
        </div>

        {/* Bottom actions */}
        <div className="space-y-4">
          {validationErrors.length > 0 && (
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
              <p className="text-red-800 font-medium mb-2">Please fix the following:</p>
              <ul className="list-disc pl-5 text-red-800 text-sm space-y-1">
                {validationErrors.map((err) => (
                  <li key={err}>{err}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="flex justify-end">
            <Button onClick={handleRun} variant="primary">
              Run Agent
            </Button>
          </div>
        </div>
      </div>

    </div>
  );
}

export default function AgentRunPage() {
  return (
    <Suspense
      fallback={
        <div className="space-y-6">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Agent Run</h1>
            <p className="text-gray-600">Loading agent run...</p>
          </div>
          <div className="animate-pulse">
            <div className="bg-white border border-gray-200 rounded-lg p-6">
              <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
              <div className="space-y-3">
                <div className="h-4 bg-gray-200 rounded"></div>
                <div className="h-4 bg-gray-200 rounded w-5/6"></div>
              </div>
            </div>
          </div>
        </div>
      }
    >
      <AgentRunContent />
    </Suspense>
  );
}
