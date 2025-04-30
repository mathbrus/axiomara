import React from 'react';
import { Chart } from 'react-chartjs-2';

interface CandleChartProps {
  data: any; // TODO: Add proper typing for OHLCV data
}

export const CandleChart: React.FC<CandleChartProps> = ({ data }) => {
  // Implementation depends on your charting library choice
  return <Chart type="candlestick" data={data} />;
}; 