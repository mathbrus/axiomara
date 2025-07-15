'use client';

import React, { Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { Layout } from '@/components/layout/Layout';
import { ExperimentForm } from '@/components/experiment/ExperimentForm';

function ExperimentContent() {
  const searchParams = useSearchParams();
  const strategyName = searchParams.get('strategy');

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          {strategyName ? `New Experiment - ${strategyName}` : 'New Experiment'}
        </h1>
        <p className="text-gray-600">
          {strategyName
            ? `Configure and start a new trading experiment with the ${strategyName} strategy`
            : 'Configure and start a new trading experiment'
          }
        </p>
      </div>

      <ExperimentForm />
    </div>
  );
}

export default function ExperimentPage() {
  return (
    <Layout>
      <Suspense fallback={
        <div className="space-y-6">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">New Experiment</h1>
            <p className="text-gray-600">Loading experiment configuration...</p>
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
      }>
        <ExperimentContent />
      </Suspense>
    </Layout>
  );
}
