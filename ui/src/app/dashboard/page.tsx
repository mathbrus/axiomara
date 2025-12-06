'use client';

import React from 'react';
import { ExperimentsList } from '@/components/dashboard/ExperimentsList';

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-1">
          Monitor your experiments and trials. Click on an experiment to view its trials and metrics.
        </p>
      </div>

      <ExperimentsList />
    </div>
  );
}
