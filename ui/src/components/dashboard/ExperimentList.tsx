'use client';

import React from 'react';
import { useExperiments } from '@/hooks/useExperiments';
import { ExperimentCard } from '@/components/dashboard/ExperimentCard';
import { Loading } from '@/components/ui/Loading';

export const ExperimentList: React.FC = () => {
  const {
    experiments,
    trials,
    loading,
    trialsLoading,
    error,
    expandedExperimentId,
    toggleExpansion
  } = useExperiments();

  if (loading) {
    return <Loading text="Loading experiments..." />;
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <p className="text-red-800">Error loading experiments: {error}</p>
      </div>
    );
  }

  if (!experiments || experiments.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-md p-8 text-center">
        <p className="text-gray-600">No experiments found. Start your first experiment to see it here.</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {experiments.map((experiment) => (
        <ExperimentCard
          key={experiment.id}
          experiment={experiment}
          trials={expandedExperimentId === experiment.id ? trials : undefined}
          trialsLoading={expandedExperimentId === experiment.id ? trialsLoading : false}
          isExpanded={expandedExperimentId === experiment.id}
          onToggleExpansion={() => toggleExpansion(experiment.id)}
        />
      ))}
    </div>
  );
};
