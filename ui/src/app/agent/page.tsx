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
          <p className="text-text-muted">Review sessions and launch new agent runs</p>
        </div>

        <Button onClick={() => router.push('/agent/run?scenario=new_strategy')} variant="primary">
          Create New Strategy
        </Button>
      </div>

      <AgentSessionsList />
    </div>
  );
}
