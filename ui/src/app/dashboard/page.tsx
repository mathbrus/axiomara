'use client';

import React from 'react';
import { ExperimentList } from '@/components/dashboard/ExperimentList';

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Monitor your experiments and trials</p>
      </div>

      <ExperimentList />
    </div>
  );
}
