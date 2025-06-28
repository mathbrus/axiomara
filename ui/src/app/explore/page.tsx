'use client';

import React from 'react';
import { Layout } from '../../components/layout/Layout';
import { OHLCVForm } from '../../components/explore/OHLCVForm';
import { DataDisplay } from '../../components/explore/DataDisplay';
import { useOHLCV } from '../../hooks/useOHLCV';

export default function ExplorePage() {
  const {
    selectedExchange,
    selectedPair,
    startTime,
    endTime,
    ohlcvData,
    availability,
    availablePairs,
    availabilityLoading,
    dataLoading,
    availabilityError,
    dataError,
    setSelectedExchange,
    setSelectedPair,
    setStartTime,
    setEndTime,
    handleFetchData,
    resetForm,
  } = useOHLCV();

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Explore OHLCV Data</h1>
          <p className="text-gray-600">Query and explore historical market data</p>
        </div>

        {/* Error Display */}
        {availabilityError && (
          <div className="bg-red-50 border border-red-200 rounded-md p-4">
            <p className="text-red-800">Error loading available exchanges: {availabilityError}</p>
          </div>
        )}

        {/* OHLCV Form */}
        <OHLCVForm
          selectedExchange={selectedExchange}
          selectedPair={selectedPair}
          startTime={startTime}
          endTime={endTime}
          availableExchanges={availability?.exchanges || []}
          availablePairs={availablePairs}
          availabilityLoading={availabilityLoading}
          dataLoading={dataLoading}
          onExchangeChange={setSelectedExchange}
          onPairChange={setSelectedPair}
          onStartTimeChange={setStartTime}
          onEndTimeChange={setEndTime}
          onFetchData={handleFetchData}
          onReset={resetForm}
        />

        {/* Data Display */}
        <DataDisplay
          data={ohlcvData}
          loading={dataLoading}
          error={dataError}
        />
      </div>
    </Layout>
  );
}
