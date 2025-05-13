import { useState, useEffect } from 'react';
import { fetchAvailableExperiments, fetchAvailableTrials } from '@/services/api/endpoints';

export interface Experiment {
  id: string;
  name: string;
  created_at: string;
  status: string;
}

export interface Trial {
  id: string;
  experiment_id: string;
  created_at: string;
  status: string;
  metrics: {
    sharpe_ratio: number;
    max_drawdown: number;
    total_return: number;
  };
}

export interface UseExperimentsReturn {
  experiments: Experiment[];
  trials: Record<string, Trial[]>;
  isLoading: boolean;
  error: string | null;
}

export const useExperiments = (): UseExperimentsReturn => {
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [trials, setTrials] = useState<Record<string, Trial[]>>({});
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadExperiments = async () => {
      try {
        const response = await fetchAvailableExperiments();
        setExperiments(response.data);
        
        // Load trials for each experiment
        const trialsData: Record<string, Trial[]> = {};
        for (const experiment of response.data) {
          const trialsResponse = await fetchAvailableTrials(experiment.id);
          trialsData[experiment.id] = trialsResponse.data;
        }
        setTrials(trialsData);
      } catch (err) {
        setError('Failed to load experiments and trials');
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    loadExperiments();
  }, []);

  return {
    experiments,
    trials,
    isLoading,
    error
  };
}; 