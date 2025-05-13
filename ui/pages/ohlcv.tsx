import React, { useState, useEffect } from 'react';
import { useAvailableData } from '@/features/ohlcv/hooks/useAvailableData';
import { useOHLCVData } from '@/features/ohlcv/hooks/useOHLCVData';
import { useOHLCVTimeRange } from '@/features/ohlcv/hooks/useOHLCVTimeRange';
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

  const {
    timeRange,
    isLoading: isLoadingTimeRange,
    error: timeRangeError,
    fetchTimeRange
  } = useOHLCVTimeRange();

  // Fetch time range when exchange and pair are selected
  useEffect(() => {
    if (selectedExchange && selectedPair) {
      fetchTimeRange(selectedExchange, selectedPair);
    }
  }, [selectedExchange, selectedPair, fetchTimeRange]);

  // Update timestamps when time range is loaded
  useEffect(() => {
    if (timeRange) {
      const minDate = new Date(timeRange.min_timestamp);
      const maxDate = new Date(timeRange.max_timestamp);
      
      // Format dates for datetime-local input
      const formatDate = (date: Date) => {
        return date.toISOString().slice(0, 16);
      };
      
      setStartTimestamp(formatDate(minDate));
      setEndTimestamp(formatDate(maxDate));
    }
  }, [timeRange]);

  const handleOHLCVRefresh = () => {
    if (!selectedExchange || !selectedPair || !startTimestamp || !endTimestamp) {
      return;
    }
    fetchOHLCVData(selectedExchange, selectedPair, startTimestamp, endTimestamp);
  };

  if (error) {
    return <ErrorMessage message={`Error loading data: ${error.message}`} />;
  }

  if (isLoadingAvailable) {
    return <LoadingSpinner />;
  }

  return (
    <Layout>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-gray-800">OHLCV Data</h1>
        
        {availableOHLCV && (
          <div className="bg-white rounded-lg shadow p-4">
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
              isLoading={isLoadingOHLCV || isLoadingTimeRange}
            />
            {timeRangeError && (
              <div className="mt-2 text-sm text-red-600">
                Error loading time range: {timeRangeError}
              </div>
            )}
          </div>
        )}
        
        <div className="bg-white rounded-lg shadow p-4">
          {ohlcvError && <ErrorMessage message={ohlcvError} />}
          {isLoadingOHLCV && <LoadingSpinner />}
          {ohlcvData && !isLoadingOHLCV && <CandleChart data={ohlcvData} />}
        </div>
      </div>
    </Layout>
  );
};

export default OHLCVPage; 