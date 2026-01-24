'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui';
import { AgentSessionsList } from '@/components/agent';

export default function AgentPage() {
  const router = useRouter();

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Agent Sessions</h1>
          <p className="text-gray-600">Review sessions and launch new agent runs</p>
        </div>

        <Button onClick={() => router.push('/agent/run?scenario=new_strategy')} variant="primary">
          Create New Strategy
        </Button>
      </div>

      <AgentSessionsList />
    </div>
  );
}
