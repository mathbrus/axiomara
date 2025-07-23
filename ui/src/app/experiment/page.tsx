'use client';

import React, { Suspense, useState } from 'react';
import { useSearchParams } from 'next/navigation';
import { ExperimentForm } from '@/components/experiment/ExperimentForm';
import { Button } from '@/components/ui';

function ExperimentContent() {
  const searchParams = useSearchParams();
  const strategyName = searchParams.get('strategy');
  const [isSubmitted, setIsSubmitted] = useState(false);

  if (isSubmitted) {
    return (
      <div className="space-y-6">
        <div className="bg-green-50 border border-green-200 rounded-lg p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <h2 className="text-lg font-medium text-green-900">Experiment Created Successfully!</h2>
              <p className="text-green-700 mt-1">
                Your experiment has been started and is now running. You can monitor its progress from the dashboard.
              </p>
            </div>
          </div>
          <div className="mt-4">
            <Button
              onClick={() => setIsSubmitted(false)}
              variant="secondary"
            >
              Create Another Experiment
            </Button>
          </div>
        </div>
      </div>
    );
  }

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

      <ExperimentForm onSuccess={() => setIsSubmitted(true)} />
    </div>
  );
}

export default function ExperimentPage() {
  return (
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
  );
}
