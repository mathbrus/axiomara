import React, { useState } from 'react';
import { useExperiments, Trial } from '@/features/experiments/hooks/useExperiments';
import { ExperimentList } from '@/features/experiments/components/ExperimentList';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorMessage } from '@/components/common/ErrorMessage';
import Layout from '@/components/layout/Layout';

const ExperimentsPage = () => {
  const { experiments, trials, isLoading, error } = useExperiments();
  const [selectedTrial, setSelectedTrial] = useState<Trial | null>(null);

  if (error) {
    return <ErrorMessage message={error} />;
  }

  if (isLoading) {
    return <LoadingSpinner />;
  }

  return (
    <Layout>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-gray-800">Experiments</h1>
        
        <div className="bg-white rounded-lg shadow p-4">
          <ExperimentList
            experiments={experiments}
            trials={trials}
            selectedTrial={selectedTrial}
            onTrialSelect={setSelectedTrial}
          />
        </div>

        {selectedTrial && (
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="text-xl font-semibold text-gray-800 mb-4">
              Trial Details: {selectedTrial.id}
            </h2>
            <div className="space-y-2">
              <p><span className="font-medium">Status:</span> {selectedTrial.status}</p>
              <p><span className="font-medium">Created:</span> {new Date(selectedTrial.created_at).toLocaleString()}</p>
              {selectedTrial.parameters && (
                <div>
                  <p className="font-medium mb-2">Parameters:</p>
                  <pre className="bg-gray-50 p-3 rounded text-sm">
                    {JSON.stringify(selectedTrial.parameters, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
};

export default ExperimentsPage; 