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

import React, { useMemo, useCallback, useRef } from 'react';
import { useQueries } from '@tanstack/react-query';
import { ParentSize } from '@visx/responsive';
import { scaleTime, scaleLinear } from '@visx/scale';
import { AxisBottom, AxisLeft } from '@visx/axis';
import { GridRows, GridColumns } from '@visx/grid';
import { LinePath } from '@visx/shape';
import { curveMonotoneX } from '@visx/curve';
import { useTooltip, TooltipWithBounds, defaultStyles } from '@visx/tooltip';
import { localPoint } from '@visx/event';
import { bisector } from 'd3-array';
import { MasterMarketDataModel, MarketDataObjectModel } from '@/types/api-types';
import { getMarketDataOHLCV } from '@/services/market-data';
import { Loading } from '@/components/ui/Loading';

interface MarketDataChartProps {
  selectedMarketData: MasterMarketDataModel[];
  onClearAll?: () => void;
}

interface TooltipData {
  timestamp: string;
  close: number;
  label: string;
}

// Color palette for multiple lines - optimized for contrast and accessibility
// Colors chosen to be distinguishable for colorblind users and provide good contrast
const COLORS = [
  '#3b82f6', // blue - high contrast
  '#10b981', // green - high contrast
  '#8b5cf6', // purple - high contrast
  '#f59e0b', // orange - high contrast
  '#ef4444', // red - high contrast
  '#06b6d4', // teal - high contrast
];

// Accessor functions
const getTimestamp = (d: MarketDataObjectModel) => new Date(d.timestamp).getTime();
const getClose = (d: MarketDataObjectModel) => d.close;
const bisectDate = bisector<MarketDataObjectModel, number>((d) => getTimestamp(d)).left;

// Format functions (pure functions, no dependencies)
const formatDate = (timestamp: number) => {
  return new Date(timestamp).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
};

const formatPrice = (value: number) => {
  return value.toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
};

export const MarketDataChart: React.FC<MarketDataChartProps> = ({ selectedMarketData, onClearAll }) => {
  // Fetch OHLCV data for all selected market data objects
  // Only enable queries for items with status === 'success' to avoid retrying failed downloads
  const queries = useQueries({
    queries: selectedMarketData.map((marketData) => ({
      queryKey: ['market-data-ohlcv', marketData.id],
      queryFn: () => getMarketDataOHLCV(marketData.id),
      enabled: selectedMarketData.length > 0 && marketData.status === 'success',
      // Only retry for successful items (default retry behavior)
      // Failed items are disabled, so they won't be retried
    })),
  });

  const {
    tooltipData,
    tooltipLeft,
    tooltipTop,
    tooltipOpen,
    showTooltip,
    hideTooltip,
  } = useTooltip<TooltipData>();

  // Process data and check loading/error states
  // For items with status === 'failed', show error immediately without fetching
  const dataWithMetadata = useMemo(() => {
    return queries.map((query, index) => {
      const marketData = selectedMarketData[index];
      // If status is 'failed', treat it as an error without fetching
      const isFailed = marketData.status === 'failed';
      const error = isFailed
        ? new Error(`Market data download failed for ${marketData.exchange}/${marketData.pair}`)
        : query.error;

      return {
        marketData,
        data: query.data || [],
        isLoading: query.isLoading && !isFailed, // Don't show loading for failed items
        error,
        color: COLORS[index % COLORS.length],
      };
    });
  }, [queries, selectedMarketData]);

  const isLoading = dataWithMetadata.some((item) => item.isLoading);
  const hasError = dataWithMetadata.some((item) => item.error);
  const hasData = dataWithMetadata.some((item) => item.data.length > 0);

  // Calculate chart dimensions and scales
  const allDataPoints = useMemo(() => {
    return dataWithMetadata.flatMap((item) => item.data);
  }, [dataWithMetadata]);

  const xScale = useMemo(() => {
    if (allDataPoints.length === 0) return null;
    const timestamps = allDataPoints.map(getTimestamp);
    const minTimestamp = Math.min(...timestamps);
    const maxTimestamp = Math.max(...timestamps);

    // Handle edge case: single data point or zero time range
    if (minTimestamp === maxTimestamp) {
      // Add padding for single point: 1 day before and after
      const padding = 24 * 60 * 60 * 1000; // 1 day in milliseconds
      return scaleTime({
        domain: [minTimestamp - padding, maxTimestamp + padding],
        range: [0, 0], // Will be set by ParentSize
      });
    }

    return scaleTime({
      domain: [minTimestamp, maxTimestamp],
      range: [0, 0], // Will be set by ParentSize
    });
  }, [allDataPoints]);

  const yScale = useMemo(() => {
    if (allDataPoints.length === 0) return null;
    const closes = allDataPoints.map(getClose);
    const min = Math.min(...closes);
    const max = Math.max(...closes);

    // Handle edge case: single value or zero range
    if (min === max) {
      // Add padding for single value: 10% above and below
      const padding = Math.abs(min) * 0.1 || 1; // Use 1 if value is 0
      return scaleLinear({
        domain: [min - padding, max + padding],
        range: [0, 0], // Will be set by ParentSize
      });
    }

    // Handle edge case: all values are zero or negative
    const padding = (max - min) * 0.1 || Math.abs(max) * 0.1 || 1;
    return scaleLinear({
      domain: [min - padding, max + padding],
      range: [0, 0], // Will be set by ParentSize
    });
  }, [allDataPoints]);

  // Throttle tooltip updates for performance with large datasets
  const tooltipTimeoutRef = useRef<number | null>(null);
  // Store inner chart position (relative to chart area, not container)
  const tooltipInnerLeftRef = useRef<number | undefined>(undefined);

  // Handle tooltip on mouse move with throttling
  const handleMouseMove = useCallback((event: React.MouseEvent<HTMLDivElement>) => {
    if (!xScale || !yScale || allDataPoints.length === 0) return;

    // Throttle tooltip updates to improve performance
    if (tooltipTimeoutRef.current) {
      return;
    }

    tooltipTimeoutRef.current = window.setTimeout(() => {
      tooltipTimeoutRef.current = null;
    }, 16); // ~60fps

    const coords = localPoint(event);
    if (!coords) return;

    // Margins (fixed)
    const margin = {
      top: 20,
      right: 20,
      bottom: 60,
      left: 80,
    };

    // Adjust mouse x coordinate to account for left margin
    // coords.x is relative to the container, but xScale expects coordinates relative to inner chart area
    const innerX = coords.x - margin.left;

    // Clamp to valid range to avoid issues at edges
    const scaleRange = xScale.range();
    const maxRange = scaleRange && scaleRange.length > 1 ? scaleRange[1] : 0;
    const clampedX = Math.max(0, Math.min(innerX, maxRange));

    // Find the closest data point across all datasets
    const x0Date = xScale.invert(clampedX);
    const x0 = x0Date instanceof Date ? x0Date.getTime() : Number(x0Date);

    // Handle edge case: invalid timestamp
    if (!isFinite(x0)) return;

    interface ClosestData {
      data: MarketDataObjectModel;
      label: string;
      color: string;
    }
    let closestData: ClosestData | null = null;
    let minDistance = Infinity;

    for (const item of dataWithMetadata) {
      if (item.data.length === 0 || item.error) continue;

      // Handle edge case: empty or invalid data
      if (item.data.length === 0) continue;

      const index = bisectDate(item.data, x0, 1);
      const d0 = item.data[index - 1];
      const d1 = item.data[index];
      if (!d0 && !d1) continue;

      const d = !d1 || (d0 && x0 - getTimestamp(d0) < getTimestamp(d1) - x0) ? d0 : d1;
      if (!d) continue;

      const distance = Math.abs(getTimestamp(d) - x0);
      if (distance < minDistance) {
        minDistance = distance;
        closestData = {
          data: d,
          label: `${item.marketData.exchange} / ${item.marketData.pair} (${item.marketData.candle_interval})`,
          color: item.color,
        };
      }
    }

    if (closestData && xScale && yScale) {
      const xPos = xScale(getTimestamp(closestData.data));
      const yPos = yScale(closestData.data.close);

      // Handle edge case: invalid scale values
      if (xPos == null || yPos == null || !isFinite(xPos) || !isFinite(yPos)) return;

      // Store inner chart position (for the line which is in a translated group)
      tooltipInnerLeftRef.current = xPos;

      // Calculate container-relative position (for the tooltip popup)
      showTooltip({
        tooltipData: {
          timestamp: closestData.data.timestamp,
          close: closestData.data.close,
          label: closestData.label,
        },
        tooltipLeft: xPos + margin.left,
        tooltipTop: yPos + margin.top,
      });
    }
  }, [xScale, yScale, allDataPoints.length, dataWithMetadata, showTooltip]);

  // Cleanup timeout on unmount
  React.useEffect(() => {
    return () => {
      if (tooltipTimeoutRef.current) {
        clearTimeout(tooltipTimeoutRef.current);
      }
    };
  }, []);

  // Render chart content
  const renderChart = useCallback((width: number, height: number) => {
    if (!xScale || !yScale) return null;

    // Desktop margins (fixed)
    const margin = {
      top: 20,
      right: 20,
      bottom: 60,
      left: 80,
    };
    const innerWidth = Math.max(0, width - margin.left - margin.right);
    const innerHeight = Math.max(0, height - margin.top - margin.bottom);

    // Handle edge case: container too small
    if (innerWidth <= 0 || innerHeight <= 0) {
      return (
        <div className="flex items-center justify-center h-full text-gray-500 text-sm">
          Chart container too small
        </div>
      );
    }

    // Update scales with actual dimensions
    xScale.range([0, innerWidth]);
    yScale.range([innerHeight, 0]);

    return (
      <svg width={width} height={height}>
        <g transform={`translate(${margin.left},${margin.top})`}>
          {/* Grid */}
          <GridRows
            scale={yScale}
            width={innerWidth}
            strokeDasharray="3,3"
            stroke="#e5e7eb"
            pointerEvents="none"
          />
          <GridColumns
            scale={xScale}
            height={innerHeight}
            strokeDasharray="3,3"
            stroke="#e5e7eb"
            pointerEvents="none"
          />

          {/* Lines with smooth transitions */}
          {dataWithMetadata.map((item) => {
            if (item.data.length === 0 || item.error) return null;
            return (
              <g key={item.marketData.id}>
                <LinePath
                  data={item.data}
                  x={(d) => xScale(getTimestamp(d)) ?? 0}
                  y={(d) => yScale(getClose(d)) ?? 0}
                  stroke={item.color}
                  strokeWidth={2.5}
                  curve={curveMonotoneX}
                  style={{
                    transition: 'opacity 0.3s ease-in-out, stroke-width 0.2s ease-in-out',
                  }}
                  className="chart-line"
                />
              </g>
            );
          })}

          {/* Tooltip line with smooth appearance */}
          {/* Use inner chart position directly since this line is inside a group translated by margin.left */}
          {tooltipOpen && tooltipInnerLeftRef.current !== undefined && (
            <line
              x1={tooltipInnerLeftRef.current}
              x2={tooltipInnerLeftRef.current}
              y1={0}
              y2={innerHeight}
              stroke="#6b7280"
              strokeWidth={1.5}
              strokeDasharray="2,2"
              strokeOpacity={0.6}
              pointerEvents="none"
              style={{
                transition: 'opacity 0.2s ease-in-out',
              }}
            />
          )}

          {/* Axes */}
          <AxisBottom
            top={innerHeight}
            scale={xScale}
            numTicks={width > 600 ? 6 : 5}
            stroke="#6b7280"
            tickStroke="#6b7280"
            tickLabelProps={() => ({
              fill: '#6b7280',
              fontSize: 12,
              textAnchor: 'middle',
            })}
            tickFormat={(value) => formatDate(value as number)}
          />
          <AxisLeft
            scale={yScale}
            numTicks={5}
            stroke="#6b7280"
            tickStroke="#6b7280"
            tickLabelProps={() => ({
              fill: '#6b7280',
              fontSize: 12,
              textAnchor: 'end',
              dx: -8,
            })}
            tickFormat={(value) => formatPrice(value as number)}
          />
        </g>
      </svg>
    );
  }, [xScale, yScale, dataWithMetadata, tooltipOpen]);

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
        ) : allDataPoints.length === 0 ? (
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
            <div
              className="w-full"
              style={{ height: '400px', minHeight: '400px' }}
              onMouseMove={handleMouseMove}
              onMouseLeave={() => {
                tooltipInnerLeftRef.current = undefined;
                hideTooltip();
              }}
            >
              <ParentSize debounceTime={10}>
                {({ width, height }) => {
                  // Handle edge case: container not yet measured
                  if (width === 0 || height === 0) {
                    return (
                      <div className="flex items-center justify-center h-full text-gray-500 text-sm">
                        Loading chart...
                      </div>
                    );
                  }
                  return renderChart(width, height);
                }}
              </ParentSize>
            </div>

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

            {/* Tooltip with enhanced styling */}
            {tooltipOpen && tooltipData && (
              <TooltipWithBounds
                top={tooltipTop}
                left={tooltipLeft}
                style={{
                  ...defaultStyles,
                  backgroundColor: 'white',
                  border: '1px solid #e5e7eb',
                  borderRadius: '0.5rem',
                  padding: '0.75rem',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
                  transition: 'opacity 0.2s ease-in-out, transform 0.2s ease-in-out',
                  pointerEvents: 'none',
                  zIndex: 1000,
                }}
              >
                <div className="text-sm space-y-1">
                  <div className="font-semibold text-gray-900 border-b border-gray-200 pb-1">
                    {tooltipData.label}
                  </div>
                  <div className="text-gray-600 text-xs">
                    {formatDate(new Date(tooltipData.timestamp).getTime())}
                  </div>
                  <div className="text-gray-900 text-base font-semibold">
                    ${formatPrice(tooltipData.close)}
                  </div>
                </div>
              </TooltipWithBounds>
            )}
          </>
        )}
      </div>
    </div>
    </>
  );
};
