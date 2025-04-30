'use client';
import dynamic from 'next/dynamic';

// Dynamically import Plotly with SSR disabled
const Plot = dynamic(() => import('react-plotly.js'), {
  ssr: false,
  loading: () => <div>Loading chart...</div>
});

export const CandleChart = ({ data }: { data: any }) => (
  <Plot
    data={[{
      x: data.timestamps,
      open: data.open,
      high: data.high,
      low: data.low,
      close: data.close,
      type: 'candlestick',
      xaxis: 'x',
      yaxis: 'y',
    }]}
    layout={{ title: 'OHLCV Chart', xaxis: { type: 'date' } }}
  />
); 