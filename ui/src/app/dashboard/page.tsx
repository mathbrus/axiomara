'use client';

import React from 'react';
import { ExperimentsList } from '@/components/dashboard/ExperimentsList';

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <p className="text-text-muted">Monitor experiments and trials</p>
      </div>

      <ExperimentsList />
    </div>
  );
}
