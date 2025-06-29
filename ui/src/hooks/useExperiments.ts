'use client';

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getExperiments, getTrials } from '../services/experiments';

export const useExperiments = () => {
  const [expandedExperimentId, setExpandedExperimentId] = useState<string | null>(null);

  const {
    data: experiments,
    isLoading: loading,
    error,
  } = useQuery({
    queryKey: ['experiments'],
    queryFn: getExperiments,
  });

  const {
    data: trials,
    isLoading: trialsLoading,
  } = useQuery({
    queryKey: ['trials', expandedExperimentId],
    queryFn: () => expandedExperimentId ? getTrials({ experiment_id: expandedExperimentId }) : Promise.resolve([]),
    enabled: !!expandedExperimentId,
  });

  const toggleExpansion = (experimentId: string) => {
    setExpandedExperimentId(expandedExperimentId === experimentId ? null : experimentId);
  };

  return {
    experiments,
    trials,
    loading,
    trialsLoading,
    error: error?.message,
    expandedExperimentId,
    toggleExpansion,
  };
};
