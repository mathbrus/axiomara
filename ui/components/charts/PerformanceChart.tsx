import React from 'react';
import { Line } from 'react-chartjs-2';

interface PerformanceChartProps {
  data: any; // TODO: Add proper typing for performance data
}

export const PerformanceChart: React.FC<PerformanceChartProps> = ({ data }) => {
  return <Line data={data} />;
}; 