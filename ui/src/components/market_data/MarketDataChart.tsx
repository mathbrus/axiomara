'use client';

/**
 * MarketDataChart Component
 *
 * Displays interactive line charts for market data visualization with support for:
 * - Single selection: One market data object displayed as a single line
 * - Multiple selections: 2-3+ market data objects displayed as multiple lines with different colors
 * - Deselecting objects: Lines smoothly fade out when datasets are deselected
 * - Different time ranges: Chart scales automatically to accommodate any time range
 * - Different intervals: Supports all candle intervals (1m, 5m, 1h, 1d, etc.)
 * - Empty states: Shows helpful empty state when no data is selected
 * - Error states: Per-dataset error handling with clear error messages
 * - Responsive behavior: Adapts to different screen sizes with responsive margins and tick counts
 *
 * @component
 * @example
 * // Single selection
 * <MarketDataChart selectedMarketData={[marketData1]} />
 *
 * // Multiple selections
 * <MarketDataChart selectedMarketData={[marketData1, marketData2, marketData3]} />
 *
 * // Empty state (no selections)
 * <MarketDataChart selectedMarketData={[]} />
 */

import React, { useMemo } from 'react';
import { useQueries } from '@tanstack/react-query';
import { MasterMarketDataModel, MarketDataObjectModel } from '@/types/api-types';
import { getMarketDataOHLCV } from '@/services/market-data';
import { Loading } from '@/components/ui/Loading';
import { TimeSeriesChart, TimeSeries } from '@/components/shared/TimeSeriesChart';

interface MarketDataChartProps {
  selectedMarketData: MasterMarketDataModel[];
  onClearAll?: () => void;
}

// Color palette for multiple lines - optimized for contrast and accessibility
const COLORS = [
  '#3b82f6', // blue
  '#10b981', // green
  '#8b5cf6', // purple
  '#f59e0b', // orange
  '#ef4444', // red
  '#06b6d4', // teal
];

// Format functions
const formatDate = (timestamp: number) => {
  return new Date(timestamp).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
};

const formatPrice = (value: number) => {
  return `$${value.toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
};

export const MarketDataChart: React.FC<MarketDataChartProps> = ({ selectedMarketData, onClearAll }) => {
  // Fetch OHLCV data for all selected market data objects
  const queries = useQueries({
    queries: selectedMarketData.map((marketData) => ({
      queryKey: ['market-data-ohlcv', marketData.id],
      queryFn: () => getMarketDataOHLCV(marketData.id),
      enabled: selectedMarketData.length > 0 && marketData.status === 'success',
    })),
  });

  // Process data and check loading/error states
  const dataWithMetadata = useMemo(() => {
    return queries.map((query, index) => {
      const marketData = selectedMarketData[index];
      const isFailed = marketData.status === 'failed';
      const error = isFailed
        ? new Error(`Market data download failed for ${marketData.exchange}/${marketData.pair}`)
        : query.error;

      return {
        marketData,
        data: query.data || [],
        isLoading: query.isLoading && !isFailed,
        error,
        color: COLORS[index % COLORS.length],
      };
    });
  }, [queries, selectedMarketData]);

  // Transform market data to TimeSeries format
  const timeSeries: TimeSeries[] = useMemo(() => {
    return dataWithMetadata
      .filter((item) => !item.error && item.data.length > 0)
      .map((item) => ({
        data: item.data.map((d: MarketDataObjectModel) => ({
          timestamp: d.timestamp, // Already in milliseconds
          value: d.close,
          label: `${item.marketData.exchange} / ${item.marketData.pair} (${item.marketData.candle_interval})`,
        })),
        label: `${item.marketData.exchange} / ${item.marketData.pair} (${item.marketData.candle_interval})`,
        color: item.color,
      }));
  }, [dataWithMetadata]);

  const isLoading = dataWithMetadata.some((item) => item.isLoading);
  const hasError = dataWithMetadata.some((item) => item.error);
  const hasData = dataWithMetadata.some((item) => item.data.length > 0);

  // Legend data - include all items with their status
  const legendItems = useMemo(() => {
    return dataWithMetadata.map((item) => ({
      label: `${item.marketData.exchange} / ${item.marketData.pair} (${item.marketData.candle_interval})`,
      color: item.color,
      hasData: item.data.length > 0,
      isLoading: item.isLoading,
      hasError: !!item.error,
    }));
  }, [dataWithMetadata]);

  // Empty state when no market data is selected
  if (selectedMarketData.length === 0) {
    return (
      <div className="bg-white border border-gray-200 rounded-lg shadow-sm min-h-[400px] transition-all duration-300">
        <div className="p-12 flex flex-col items-center justify-center min-h-[400px]">
          {/* Chart Icon */}
          <svg
            className="w-16 h-16 text-gray-400 mb-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
            />
          </svg>

          {/* Title */}
          <h2 className="text-lg font-semibold text-gray-900 mb-2">Market Data Visualization</h2>

          {/* Description */}
          <p className="text-sm text-gray-600 text-center max-w-md mb-6">
            Select market data objects from the list below to visualize price trends and compare datasets.
          </p>

          {/* Helpful Tips */}
          <div className="text-xs text-gray-500 space-y-1">
            <div className="flex items-center gap-2">
              <span>•</span>
              <span>Click any row to select</span>
            </div>
            <div className="flex items-center gap-2">
              <span>•</span>
              <span>Select multiple for comparison</span>
            </div>
            <div className="flex items-center gap-2">
              <span>•</span>
              <span>Hover for detailed values</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <>
      {/* Add CSS for smooth line animations */}
      <style>{`
        @keyframes chartLineFadeIn {
          from {
            opacity: 0;
          }
          to {
            opacity: 1;
          }
        }
        .chart-line {
          animation: chartLineFadeIn 0.4s ease-out;
        }
      `}</style>

      <div className="bg-white border border-gray-200 rounded-lg shadow-sm min-h-[400px] transition-all duration-300">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">Market Data Analysis</h2>
            <p className="text-sm text-gray-600 mt-1">
              Analysing {selectedMarketData.length} dataset{selectedMarketData.length !== 1 ? 's' : ''}
            </p>
          </div>
          {onClearAll && (
            <button
              onClick={onClearAll}
              className="px-3 py-1.5 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors duration-150"
            >
              Clear all
            </button>
          )}
        </div>
      </div>

      {/* Chart Area */}
      <div className="p-6">
        {isLoading && !hasData ? (
          <div className="flex items-center justify-center min-h-[400px]">
            <Loading text="Loading market data..." />
          </div>
        ) : hasError && !hasData ? (
          <div className="min-h-[400px] flex items-center justify-center">
            <div className="bg-red-50 border border-red-200 rounded-md p-4 max-w-md">
              <p className="text-red-800">
                {dataWithMetadata
                  .filter((item) => item.error)
                  .map((item) => `Failed to load ${item.marketData.exchange}/${item.marketData.pair}`)
                  .join(', ')}
              </p>
            </div>
          </div>
        ) : timeSeries.length === 0 || timeSeries.every((s) => s.data.length === 0) ? (
          <div className="min-h-[400px] flex flex-col items-center justify-center">
            <p className="text-gray-600 mb-2">No data available for selected market data objects.</p>
            {dataWithMetadata.some((item) => item.data.length === 0 && !item.isLoading && !item.error) && (
              <p className="text-sm text-gray-500">
                Some datasets may be empty or still processing.
              </p>
            )}
          </div>
        ) : (
          <>
            <TimeSeriesChart
              series={timeSeries}
              colors={COLORS}
              height={400}
              formatDate={formatDate}
              formatValue={formatPrice}
            />

            {/* Legend with enhanced styling */}
            {legendItems.length > 0 && (
              <div className="mt-6 px-2">
                <div className="flex flex-wrap gap-x-6 gap-y-3 justify-center items-center">
                  {legendItems.map((item, index) => (
                    <div
                      key={index}
                      className="flex items-center group transition-all duration-200"
                    >
                      <div
                        className={`w-12 h-1 mr-2.5 rounded-sm transition-all duration-200 ${
                          !item.hasData || item.hasError
                            ? 'opacity-50'
                            : 'group-hover:opacity-80 group-hover:h-1.5'
                        }`}
                        style={{ backgroundColor: item.color }}
                      />
                      <span
                        className={`text-sm font-medium transition-colors duration-200 ${
                          item.hasError
                            ? 'text-red-600'
                            : item.hasData
                            ? 'text-gray-700 group-hover:text-gray-900'
                            : 'text-gray-400'
                        }`}
                      >
                        {item.label}
                        {item.isLoading && (
                          <span className="ml-1.5 text-xs text-gray-500">(loading...)</span>
                        )}
                        {item.hasError && (
                          <span className="ml-1.5 text-xs text-red-500">(error)</span>
                        )}
                        {!item.hasData && !item.isLoading && !item.hasError && (
                          <span className="ml-1.5 text-xs text-gray-400">(no data)</span>
                        )}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Error messages for individual datasets */}
            {dataWithMetadata.some((item) => item.error) && (
              <div className="mt-4 space-y-2">
                {dataWithMetadata
                  .filter((item) => item.error)
                  .map((item) => (
                    <div
                      key={item.marketData.id}
                      className="bg-red-50 border border-red-200 rounded-md p-3"
                    >
                      <p className="text-sm text-red-800">
                        Failed to load {item.marketData.exchange}/{item.marketData.pair}:{' '}
                        {item.error instanceof Error ? item.error.message : 'Unknown error'}
                      </p>
                    </div>
                  ))}
              </div>
            )}

            {/* Loading indicators for individual datasets */}
            {dataWithMetadata.some((item) => item.isLoading && item.data.length === 0) && (
              <div className="mt-4 space-y-2">
                {dataWithMetadata
                  .filter((item) => item.isLoading && item.data.length === 0)
                  .map((item) => (
                    <div key={item.marketData.id} className="flex items-center gap-2 text-sm text-gray-600">
                      <Loading size="small" />
                      <span>
                        Loading {item.marketData.exchange}/{item.marketData.pair} data...
                      </span>
                    </div>
                  ))}
              </div>
            )}

          </>
        )}
      </div>
    </div>
    </>
  );
};
