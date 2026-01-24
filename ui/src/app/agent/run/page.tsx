'use client';

import React, { Suspense, useMemo, useState } from 'react';
import Link from 'next/link';
import { useRouter, useSearchParams } from 'next/navigation';
import { useMutation, useQuery } from '@tanstack/react-query';
import { acceptAgentResult, getAgentSession, runAgent } from '@/services/agent';
import { Button, Input, Loading } from '@/components/ui';
import { AgentRunRequest } from '@/types/api-types';
import { TerminalOutput } from '@/components/shared/TerminalOutput';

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
  const [copySuccess, setCopySuccess] = useState<string | null>(null);
  const [acceptSuccess, setAcceptSuccess] = useState<string | null>(null);

  const {
    data: session,
    isLoading: sessionLoading,
    error: sessionError,
  } = useQuery({
    queryKey: ['agent-session', sessionId],
    queryFn: () => getAgentSession(sessionId as string),
    enabled: !!sessionId,
  });

  // If `session_id` is provided, we must use the session's scenario.
  const scenario = sessionId ? normalizeScenario(session?.scenario) : scenarioParam;

  const nextRunNumber = useMemo(() => {
    if (!sessionId || !session) return null;
    return session.number_of_runs + 1;
  }, [sessionId, session]);

  const runMutation = useMutation({
    mutationFn: (request: AgentRunRequest) => runAgent(request),
    onSuccess: () => {
      setCopySuccess(null);
      setAcceptSuccess(null);
      setValidationErrors([]);
    },
  });

  const acceptMutation = useMutation({
    mutationFn: (runSessionId: string) => acceptAgentResult(runSessionId),
    onSuccess: () => {
      setAcceptSuccess('Strategy saved successfully.');
    },
  });

  const handleRun = async () => {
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

    await runMutation.mutateAsync(request);
  };

  const handleAccept = async (runSessionId: string) => {
    setAcceptSuccess(null);
    await acceptMutation.mutateAsync(runSessionId);
    router.push('/strategy');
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
      <div>
        <Link
          href="/agent"
          className="text-sm text-blue-600 hover:text-blue-800"
        >
          ← Back to Agent Sessions
        </Link>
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

      {/* Session */}
      <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-6">
        <h2 className="text-lg font-medium text-gray-900 mb-2">Session</h2>

        {!sessionId ? (
          <div className="text-sm text-gray-700">
            <p className="font-medium text-gray-900">New Session</p>
            <p className="text-gray-600">Creating new session.</p>
          </div>
        ) : sessionLoading ? (
          <Loading text="Loading session..." />
        ) : sessionError ? (
          <div className="bg-red-50 border border-red-200 rounded-md p-4">
            <p className="text-red-800">Error loading session: {sessionError?.message || 'Unknown error'}</p>
          </div>
        ) : session ? (
          <dl className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
            <div className="flex gap-2">
              <dt className="font-medium text-gray-700 w-36">Session ID</dt>
              <dd className="text-gray-900">{session.id}</dd>
            </div>
            <div className="flex gap-2">
              <dt className="font-medium text-gray-700 w-36">Scenario</dt>
              <dd className="text-gray-900">{session.scenario}</dd>
            </div>
            <div className="flex gap-2">
              <dt className="font-medium text-gray-700 w-36">Next run</dt>
              <dd className="text-gray-900">{nextRunNumber !== null ? `Run #${nextRunNumber}` : 'N/A'}</dd>
            </div>
            <div className="flex gap-2">
              <dt className="font-medium text-gray-700 w-36">Total runs</dt>
              <dd className="text-gray-900">{session.number_of_runs}</dd>
            </div>
          </dl>
        ) : (
          <p className="text-sm text-gray-600">Session not found.</p>
        )}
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

        {/* Action */}
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-6">
          <h2 className="text-lg font-medium text-gray-900 mb-4">Action</h2>
          {validationErrors.length > 0 && (
            <div className="mb-4 bg-red-50 border border-red-200 rounded-md p-4">
              <p className="text-red-800 font-medium mb-2">Please fix the following:</p>
              <ul className="list-disc pl-5 text-red-800 text-sm space-y-1">
                {validationErrors.map((err) => (
                  <li key={err}>{err}</li>
                ))}
              </ul>
            </div>
          )}
          <div className="flex items-center gap-3">
            <Button onClick={handleRun} variant="primary" disabled={runMutation.isPending}>
              {runMutation.isPending ? 'Running...' : 'Run Agent'}
            </Button>
          </div>
        </div>
      </div>

      {/* Results */}
      {(runMutation.data || runMutation.isError) && (
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-6 space-y-4">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h2 className="text-lg font-medium text-gray-900">Results</h2>
              {runMutation.data ? (
                <p className="text-sm text-gray-600 mt-1">
                  Status: <span className="font-medium text-gray-900">{runMutation.data.status}</span> • Session:{' '}
                  <span className="font-medium text-gray-900">{runMutation.data.session_id}</span> • Run:{' '}
                  <span className="font-medium text-gray-900">{runMutation.data.run_number}</span>
                </p>
              ) : null}
            </div>
          </div>

          {runMutation.isError && (
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
              <p className="text-red-800">Error running agent: {runMutation.error?.message || 'Unknown error'}</p>
            </div>
          )}

          {runMutation.data?.error_message && (
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
              <p className="text-red-800">{runMutation.data.error_message}</p>
            </div>
          )}

          {acceptMutation.isError && (
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
              <p className="text-red-800">Error saving strategy: {acceptMutation.error?.message || 'Unknown error'}</p>
            </div>
          )}

          {acceptSuccess && (
            <div className="bg-green-50 border border-green-200 rounded-md p-4">
              <p className="text-green-800">{acceptSuccess}</p>
            </div>
          )}

          {copySuccess && (
            <div className="bg-green-50 border border-green-200 rounded-md p-4">
              <p className="text-green-800">{copySuccess}</p>
            </div>
          )}

          {runMutation.data?.code ? (
            <div className="space-y-3">
              <TerminalOutput
                title="Generated code"
                content={runMutation.data.code}
                variant="code"
                showCopy
                onCopy={() => setCopySuccess('Copied to clipboard.')}
              />

              <div className="flex items-center gap-3">
                <Button
                  variant="primary"
                  onClick={() => handleAccept(runMutation.data!.session_id)}
                  disabled={acceptMutation.isPending}
                >
                  {acceptMutation.isPending ? 'Saving...' : 'Accept & Save Strategy'}
                </Button>
              </div>
            </div>
          ) : null}
        </div>
      )}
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
