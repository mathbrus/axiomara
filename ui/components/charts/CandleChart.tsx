import React from 'react';
import dynamic from 'next/dynamic';
import { Data, Layout } from 'plotly.js';
import { OHLCVData } from '@/types/api.types';

const Plot = dynamic(() => import('react-plotly.js'), { ssr: false });

interface CandleChartProps {
  data: OHLCVData[];
}

export const CandleChart: React.FC<CandleChartProps> = ({ data }) => {
  // Transform the data for Plotly
  const x = data.map(d => new Date(d.timestamp));
  const open = data.map(d => d.open);
  const high = data.map(d => d.high);
  const low = data.map(d => d.low);
  const close = data.map(d => d.close);

  const trace: Partial<Data> = {
    x: x,
    open: open,
    high: high,
    low: low,
    close: close,
    type: 'candlestick',
    name: 'OHLCV',
    increasing: { line: { color: 'green' } },
    decreasing: { line: { color: 'red' } },
  };

  const layout: Partial<Layout> = {
    title: 'OHLCV Chart',
    xaxis: {
      type: 'date',
      title: 'Date',
    },
    yaxis: {
      title: 'Price',
    },
    dragmode: 'zoom',
    showlegend: false,
  };

  const config = {
    responsive: true,
    displayModeBar: true,
    displaylogo: false,
  };

  return (
    <Plot
      data={[trace]}
      layout={layout}
      config={config}
      style={{ width: '100%', height: '500px' }}
    />
  );
}; 