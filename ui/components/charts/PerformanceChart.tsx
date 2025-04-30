import React from 'react';
import dynamic from 'next/dynamic';
import { Data, Layout } from 'plotly.js';
import { PerformanceData } from '@/types/api.types';

const Plot = dynamic(() => import('react-plotly.js'), { ssr: false });

interface PerformanceChartProps {
  data: PerformanceData[];
}

export const PerformanceChart: React.FC<PerformanceChartProps> = ({ data }) => {
  const x = data.map(d => new Date(d.timestamp));
  const y = data.map(d => d.value);

  const trace: Partial<Data> = {
    x: x,
    y: y,
    type: 'scatter',
    mode: 'lines',
    name: 'Performance',
    line: {
      color: 'blue',
      width: 2
    }
  };

  const layout: Partial<Layout> = {
    title: 'Performance Chart',
    xaxis: {
      type: 'date',
      title: 'Date',
    },
    yaxis: {
      title: 'Value',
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