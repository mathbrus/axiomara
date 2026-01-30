'use client';

/**
 * TimeSeriesChart Component
 *
 * A reusable time series chart component built with @visx that supports:
 * - Multiple time series with distinct colors
 * - Interactive tooltips
 * - Responsive behavior
 * - Customizable formatting
 * - Works with timestamps as numbers (milliseconds since epoch)
 *
 * @component
 */

import React, { useMemo, useCallback, useRef } from 'react';
import { ParentSize } from '@visx/responsive';
import { scaleTime, scaleLinear } from '@visx/scale';
import { AxisBottom, AxisLeft } from '@visx/axis';
import { GridRows, GridColumns } from '@visx/grid';
import { LinePath } from '@visx/shape';
import { curveMonotoneX } from '@visx/curve';
import { useTooltip, TooltipWithBounds, defaultStyles } from '@visx/tooltip';
import { localPoint } from '@visx/event';
import { bisector } from 'd3-array';

export interface TimeSeriesDataPoint {
  timestamp: number; // milliseconds since epoch
  value: number;
  label?: string;
}

export interface TimeSeries {
  data: TimeSeriesDataPoint[];
  label?: string;
  color?: string;
}

export interface TimeSeriesChartProps {
  series: TimeSeries[];
  colors?: string[];
  height?: number;
  margin?: {
    top?: number;
    right?: number;
    bottom?: number;
    left?: number;
  };
  formatDate?: (timestamp: number) => string;
  formatValue?: (value: number) => string;
  onTooltipData?: (data: TimeSeriesDataPoint | null) => void;
}

interface TooltipData {
  timestamp: number;
  value: number;
  label?: string;
}

// Default color palette
const DEFAULT_COLORS = [
  '#3b82f6', // blue
  '#10b981', // green
  '#8b5cf6', // purple
  '#f59e0b', // orange
  '#ef4444', // red
  '#06b6d4', // teal
];

// Default margin for charts
const DEFAULT_MARGIN = {
  top: 20,
  right: 20,
  bottom: 60,
  left: 80,
};

// Accessor functions
const getTimestamp = (d: TimeSeriesDataPoint) => d.timestamp;
const getValue = (d: TimeSeriesDataPoint) => d.value;
const bisectDate = bisector<TimeSeriesDataPoint, number>((d) => getTimestamp(d)).left;

// Default format functions
const defaultFormatDate = (timestamp: number) => {
  return new Date(timestamp).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
};

const defaultFormatValue = (value: number) => {
  return value.toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
};

export const TimeSeriesChart: React.FC<TimeSeriesChartProps> = ({
  series,
  colors = DEFAULT_COLORS,
  height = 400,
  margin: marginProp,
  formatDate = defaultFormatDate,
  formatValue = defaultFormatValue,
  onTooltipData,
}) => {
  const margin = useMemo(() => ({ ...DEFAULT_MARGIN, ...marginProp }), [marginProp]);

  const {
    tooltipData,
    tooltipLeft,
    tooltipTop,
    tooltipOpen,
    showTooltip,
    hideTooltip,
  } = useTooltip<TooltipData>();

  // Flatten all data points for scale calculation
  const allDataPoints = useMemo(() => {
    return series.flatMap((s) => s.data);
  }, [series]);

  // Prepare series with colors
  const seriesWithColors = useMemo(() => {
    return series.map((s, index) => ({
      ...s,
      color: s.color || colors[index % colors.length],
    }));
  }, [series, colors]);

  // Calculate X scale (time)
  const xScale = useMemo(() => {
    if (allDataPoints.length === 0) return null;
    const timestamps = allDataPoints.map(getTimestamp);
    const minTimestamp = Math.min(...timestamps);
    const maxTimestamp = Math.max(...timestamps);

    // Handle edge case: single data point or zero time range
    if (minTimestamp === maxTimestamp) {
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

  // Calculate Y scale (value)
  const yScale = useMemo(() => {
    if (allDataPoints.length === 0) return null;
    const values = allDataPoints.map(getValue);
    const min = Math.min(...values);
    const max = Math.max(...values);

    // Handle edge case: single value or zero range
    if (min === max) {
      const padding = Math.abs(min) * 0.1 || 1;
      return scaleLinear({
        domain: [min - padding, max + padding],
        range: [0, 0], // Will be set by ParentSize
      });
    }

    const padding = (max - min) * 0.1 || Math.abs(max) * 0.1 || 1;
    return scaleLinear({
      domain: [min - padding, max + padding],
      range: [0, 0], // Will be set by ParentSize
    });
  }, [allDataPoints]);

  // Throttle tooltip updates for performance
  const tooltipTimeoutRef = useRef<number | null>(null);
  const tooltipInnerLeftRef = useRef<number | undefined>(undefined);

  // Handle tooltip on mouse move
  const handleMouseMove = useCallback(
    (event: React.MouseEvent<HTMLDivElement>) => {
      if (!xScale || !yScale || allDataPoints.length === 0) return;

      // Throttle tooltip updates
      if (tooltipTimeoutRef.current) {
        return;
      }

      tooltipTimeoutRef.current = window.setTimeout(() => {
        tooltipTimeoutRef.current = null;
      }, 16); // ~60fps

      const coords = localPoint(event);
      if (!coords) return;

      const innerX = coords.x - margin.left;
      const scaleRange = xScale.range();
      const maxRange = scaleRange && scaleRange.length > 1 ? scaleRange[1] : 0;
      const clampedX = Math.max(0, Math.min(innerX, maxRange));

      const x0Date = xScale.invert(clampedX);
      const x0 = x0Date instanceof Date ? x0Date.getTime() : Number(x0Date);

      if (!isFinite(x0)) return;

      interface ClosestData {
        data: TimeSeriesDataPoint;
        label?: string;
        color: string;
      }
      let closestData: ClosestData | null = null;
      let minDistance = Infinity;

      for (const s of seriesWithColors) {
        if (s.data.length === 0) continue;

        const index = bisectDate(s.data, x0, 1);
        const d0 = s.data[index - 1];
        const d1 = s.data[index];
        if (!d0 && !d1) continue;

        const d = !d1 || (d0 && x0 - getTimestamp(d0) < getTimestamp(d1) - x0) ? d0 : d1;
        if (!d) continue;

        const distance = Math.abs(getTimestamp(d) - x0);
        if (distance < minDistance) {
          minDistance = distance;
          closestData = {
            data: d,
            label: d.label || s.label,
            color: s.color || colors[0],
          };
        }
      }

      if (closestData && xScale && yScale) {
        const xPos = xScale(getTimestamp(closestData.data));
        const yPos = yScale(closestData.data.value);

        if (xPos == null || yPos == null || !isFinite(xPos) || !isFinite(yPos)) return;

        tooltipInnerLeftRef.current = xPos;

        showTooltip({
          tooltipData: {
            timestamp: closestData.data.timestamp,
            value: closestData.data.value,
            label: closestData.label,
          },
          tooltipLeft: xPos + margin.left,
          tooltipTop: yPos + margin.top,
        });

        if (onTooltipData) {
          onTooltipData(closestData.data);
        }
      }
    },
    [xScale, yScale, allDataPoints.length, seriesWithColors, showTooltip, margin, colors, onTooltipData]
  );

  // Cleanup timeout on unmount
  React.useEffect(() => {
    return () => {
      if (tooltipTimeoutRef.current) {
        clearTimeout(tooltipTimeoutRef.current);
      }
    };
  }, []);

  // Render chart content
  const renderChart = useCallback(
    (width: number, chartHeight: number) => {
      if (!xScale || !yScale) return null;

      const innerWidth = Math.max(0, width - margin.left - margin.right);
      const innerHeight = Math.max(0, chartHeight - margin.top - margin.bottom);

      if (innerWidth <= 0 || innerHeight <= 0) {
        return (
          <div className="flex items-center justify-center h-full text-text-muted text-sm">
            Chart container too small
          </div>
        );
      }

      // Update scales with actual dimensions
      xScale.range([0, innerWidth]);
      yScale.range([innerHeight, 0]);

      return (
        <svg width={width} height={chartHeight}>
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

            {/* Lines */}
            {seriesWithColors.map((s, index) => {
              if (s.data.length === 0) return null;
              return (
                <g key={index}>
                  <LinePath
                    data={s.data}
                    x={(d) => xScale(getTimestamp(d)) ?? 0}
                    y={(d) => yScale(getValue(d)) ?? 0}
                    stroke={s.color}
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

            {/* Tooltip line */}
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
              tickFormat={(value) => formatValue(value as number)}
            />
          </g>
        </svg>
      );
    },
    [xScale, yScale, seriesWithColors, margin, tooltipOpen, formatDate, formatValue]
  );

  if (allDataPoints.length === 0) {
    return (
      <div className="flex items-center justify-center h-full text-text-muted text-sm">
        No data available
      </div>
    );
  }

  return (
    <>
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
      <div
        className="w-full"
        style={{ height: `${height}px`, minHeight: `${height}px` }}
        onMouseMove={handleMouseMove}
        onMouseLeave={() => {
          tooltipInnerLeftRef.current = undefined;
          hideTooltip();
          if (onTooltipData) {
            onTooltipData(null);
          }
        }}
      >
        <ParentSize debounceTime={10}>
          {({ width, height: parentHeight }) => {
            if (width === 0 || parentHeight === 0) {
              return (
                <div className="flex items-center justify-center h-full text-text-muted text-sm">
                  Loading chart...
                </div>
              );
            }
            return renderChart(width, height);
          }}
        </ParentSize>
      </div>

      {/* Tooltip */}
      {tooltipOpen && tooltipData && (
        <TooltipWithBounds
          top={tooltipTop}
          left={tooltipLeft}
          style={{
            ...defaultStyles,
            backgroundColor: 'var(--color-card)',
            border: '1px solid var(--color-surface-border)',
            borderRadius: '0.5rem',
            padding: '0.75rem',
            boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
            transition: 'opacity 0.2s ease-in-out, transform 0.2s ease-in-out',
            pointerEvents: 'none',
            zIndex: 1000,
          }}
        >
          <div className="text-sm space-y-1">
            {tooltipData.label && (
              <div className="font-semibold text-text border-b border-surface-border pb-1">
                {tooltipData.label}
              </div>
            )}
            <div className="text-text-muted text-xs">{formatDate(tooltipData.timestamp)}</div>
            <div className="text-text text-base font-semibold">{formatValue(tooltipData.value)}</div>
          </div>
        </TooltipWithBounds>
      )}
    </>
  );
};
