import React, { useState } from 'react';
import { useAvailableData } from '@/hooks/common/useAvailableData';
import { useOHLCVData } from '@/features/ohlcv/hooks/useOHLCVData';
import { OHLCVControls } from '@/features/ohlcv/components/OHLCVControls';
import { CandleChart } from '@/components/charts/CandleChart';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorMessage } from '@/components/common/ErrorMessage';
import Layout from '@/components/layout/Layout';

const OHLCVPage = () => {
  const { availableOHLCV, isLoading: isLoadingAvailable, error } = useAvailableData();
  
  const [selectedExchange, setSelectedExchange] = useState<string>('');
  const [selectedPair, setSelectedPair] = useState<string>('');
  const [startTimestamp, setStartTimestamp] = useState<string>('');
  const [endTimestamp, setEndTimestamp] = useState<string>('');
  
  const { 
    chartData: ohlcvData, 
    isLoading: isLoadingOHLCV,
    fetchData: fetchOHLCVData,
    error: ohlcvError
  } = useOHLCVData();

  const handleOHLCVRefresh = () => {
    fetchOHLCVData(
      selectedExchange,
      selectedPair,
      startTimestamp,
      endTimestamp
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
        <h1 className="text-3xl font-bold text-gray-800 mb-8">OHLCV Analysis</h1>
        
        {availableOHLCV && (
          <div className="bg-white rounded-lg border border-gray-200 p-6 mb-8">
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
          </div>
        )}
        
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          {ohlcvError && <ErrorMessage message={ohlcvError} />}
          {ohlcvData && <CandleChart data={ohlcvData} />}
        </div>
      </div>
    </Layout>
  );
};

export default OHLCVPage; 