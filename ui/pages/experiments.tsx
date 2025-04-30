import React, { useState } from 'react';
import { useAvailableData } from '@/hooks/common/useAvailableData';
import { usePerformanceData } from '@/features/performance/hooks/usePerformanceData';
import { PerformanceChart } from '@/components/charts/PerformanceChart';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorMessage } from '@/components/common/ErrorMessage';
import Layout from '@/components/layout/Layout';

interface Experiment {
  strategy_name: string;
  experiment_id: string;
  trial_id: string;
  start_time: number;
  end_time: number;
  status: string;
  metrics: {
    sharpe_ratio: number;
    max_drawdown: number;
    total_return: number;
  };
}

const ExperimentsPage = () => {
  const { availablePerformance, isLoading: isLoadingAvailable, error } = useAvailableData();
  const [selectedExperiment, setSelectedExperiment] = useState<Experiment | null>(null);
  
  const { 
    chartData: performanceData,
    isLoading: isLoadingPerformance,
    fetchData: fetchPerformanceData,
    error: performanceError
  } = usePerformanceData();

  // Mock data for experiments - replace with actual API call
  const experiments: Experiment[] = [
    {
      strategy_name: "Moving Average Crossover",
      experiment_id: "exp1",
      trial_id: "trial1",
      start_time: Date.now() - 7 * 24 * 60 * 60 * 1000,
      end_time: Date.now(),
      status: "completed",
      metrics: {
        sharpe_ratio: 1.5,
        max_drawdown: -0.12,
        total_return: 0.25
      }
    },
    // Add more mock experiments as needed
  ];

  const handleExperimentSelect = (experiment: Experiment) => {
    setSelectedExperiment(experiment);
    fetchPerformanceData(
      experiment.strategy_name,
      experiment.experiment_id,
      experiment.trial_id
    );
  };

  if (error) {
    return <ErrorMessage message={`Error loading data: ${error.message}`} />;
  }

  if (isLoadingAvailable) {
    return <LoadingSpinner />;
  }

  return (
    <Layout>
      <div className="py-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-8">Experiments</h1>
        
        <div className="bg-white rounded-lg border border-gray-200 overflow-hidden mb-8">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Strategy
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Experiment ID
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Sharpe Ratio
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Max Drawdown
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Total Return
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {experiments.map((experiment) => (
                <tr 
                  key={`${experiment.strategy_name}-${experiment.experiment_id}-${experiment.trial_id}`}
                  onClick={() => handleExperimentSelect(experiment)}
                  className={`cursor-pointer hover:bg-gray-50 ${
                    selectedExperiment?.experiment_id === experiment.experiment_id ? 'bg-blue-50' : ''
                  }`}
                >
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-800">
                    {experiment.strategy_name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                    {experiment.experiment_id}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                    <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                      experiment.status === 'completed' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                    }`}>
                      {experiment.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                    {experiment.metrics.sharpe_ratio.toFixed(2)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                    {(experiment.metrics.max_drawdown * 100).toFixed(2)}%
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                    {(experiment.metrics.total_return * 100).toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {selectedExperiment && (
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-4">
              Performance Analysis: {selectedExperiment.strategy_name}
            </h2>
            {performanceError && <ErrorMessage message={performanceError} />}
            {performanceData && <PerformanceChart data={performanceData} />}
          </div>
        )}
      </div>
    </Layout>
  );
};

export default ExperimentsPage; 