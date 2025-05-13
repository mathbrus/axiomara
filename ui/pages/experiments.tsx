import React, { useState } from 'react';
import { useExperiments } from '@/hooks/common/useExperiments';
import { ExperimentList } from '@/features/experiments/components/ExperimentList';
import { PerformanceChart } from '@/components/charts/PerformanceChart';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorMessage } from '@/components/common/ErrorMessage';
import Layout from '@/components/layout/Layout';
import { fetchPerformance } from '@/services/api/endpoints';
import { Trial } from '@/hooks/common/useExperiments';

const ExperimentsPage = () => {
  const { experiments, trials, isLoading, error } = useExperiments();
  const [selectedTrial, setSelectedTrial] = useState<Trial | null>(null);
  const [performanceData, setPerformanceData] = useState<any>(null);

  const handleTrialSelect = async (trial: Trial) => {
    setSelectedTrial(trial);
    try {
      const response = await fetchPerformance({ trial_id: trial.id });
      setPerformanceData(response.data);
    } catch (err) {
      console.error('Failed to load performance data:', err);
    }
  };

  if (error) {
    return <ErrorMessage message={error} />;
  }

  if (isLoading) {
    return <LoadingSpinner />;
  }

  return (
    <Layout>
      <div className="py-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-8">Experiments</h1>
        
        <ExperimentList
          experiments={experiments}
          trials={trials}
          selectedTrial={selectedTrial}
          onTrialSelect={handleTrialSelect}
        />

        {selectedTrial && performanceData && (
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-4">
              Performance Analysis: Trial {selectedTrial.id}
            </h2>
            <PerformanceChart data={performanceData} />
          </div>
        )}
      </div>
    </Layout>
  );
};

export default ExperimentsPage; 