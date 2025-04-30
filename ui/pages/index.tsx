import React, { useState } from 'react';
import { ViewType } from '@/types/api.types';
import { useAvailableData } from '@/hooks/common/useAvailableData';
import { useOHLCVData } from '@/features/ohlcv/hooks/useOHLCVData';
import { usePerformanceData } from '@/features/performance/hooks/usePerformanceData';
import { OHLCVControls } from '@/features/ohlcv/components/OHLCVControls';
import { PerformanceControls } from '@/features/performance/components/PerformanceControls';
import { CandleChart } from '@/components/charts/CandleChart';
import { PerformanceChart } from '@/components/charts/PerformanceChart';
import { Select } from '@/components/common/Select';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorMessage } from '@/components/common/ErrorMessage';

const Home = () => {
  // View type state
  const [viewType, setViewType] = useState<ViewType>('ohlcv');
  
  // Available data
  const { availableOHLCV, availablePerformance, isLoading: isLoadingAvailable, error } = useAvailableData();
  
  // OHLCV states
  const [selectedExchange, setSelectedExchange] = useState<string>('');
  const [selectedPair, setSelectedPair] = useState<string>('');
  const [startTimestamp, setStartTimestamp] = useState<string>('');
  const [endTimestamp, setEndTimestamp] = useState<string>('');
  
  // Performance states
  const [selectedStrategy, setSelectedStrategy] = useState<string>('');
  const [selectedExperiment, setSelectedExperiment] = useState<string>('');
  const [selectedTrial, setSelectedTrial] = useState<string>('');
  
  // Data hooks
  const { 
    chartData: ohlcvData, 
    isLoading: isLoadingOHLCV,
    fetchData: fetchOHLCVData,
    error: ohlcvError
  } = useOHLCVData();
  
  const { 
    chartData: performanceData,
    isLoading: isLoadingPerformance,
    fetchData: fetchPerformanceData,
    error: performanceError
  } = usePerformanceData();

  const handleOHLCVRefresh = () => {
    fetchOHLCVData(
      selectedExchange,
      selectedPair,
      startTimestamp,
      endTimestamp
    );
  };

  const handlePerformanceRefresh = () => {
    fetchPerformanceData(
      selectedStrategy,
      selectedExperiment,
      selectedTrial
    );
  };

  if (error) {
    return <ErrorMessage message={`Error loading data: ${error.message}`} />;
  }

  if (isLoadingAvailable) {
    return <LoadingSpinner />;
  }

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Trading Dashboard</h1>
      
      <Select
        value={viewType}
        onChange={(value) => setViewType(value as ViewType)}
        options={['ohlcv', 'performance']}
        placeholder="Select View Type"
        className="mb-6"
      />
      
      {viewType === 'ohlcv' && availableOHLCV && (
        <OHLCVControls
          availability={availableOHLCV}
          selectedExchange={selectedExchange}
          selectedPair={selectedPair}
          startTimestamp={startTimestamp}
          endTimestamp={endTimestamp}
          onExchangeChange={setSelectedExchange}
          onPairChange={setSelectedPair}
          onStartTimestampChange={setStartTimestamp}
          onEndTimestampChange={setEndTimestamp}
          onRefresh={handleOHLCVRefresh}
          isLoading={isLoadingOHLCV}
        />
      )}
      
      {viewType === 'performance' && availablePerformance && (
        <PerformanceControls
          availability={availablePerformance}
          selectedStrategy={selectedStrategy}
          selectedExperiment={selectedExperiment}
          selectedTrial={selectedTrial}
          onStrategyChange={setSelectedStrategy}
          onExperimentChange={setSelectedExperiment}
          onTrialChange={setSelectedTrial}
          onRefresh={handlePerformanceRefresh}
          isLoading={isLoadingPerformance}
        />
      )}
      
      <div className="mt-6">
        {viewType === 'ohlcv' && (
          <>
            {ohlcvError && <ErrorMessage message={ohlcvError} />}
            {ohlcvData && <CandleChart data={ohlcvData} />}
          </>
        )}
        {viewType === 'performance' && (
          <>
            {performanceError && <ErrorMessage message={performanceError} />}
            {performanceData && <PerformanceChart data={performanceData} />}
          </>
        )}
      </div>
    </div>
  );
};

export default Home; 