'use client';
import dynamic from 'next/dynamic';
import { Chart } from 'chart.js/auto';
import { CategoryScale } from 'chart.js';

Chart.register(CategoryScale);

// If using react-chartjs-2, you might want to dynamically import it as well
const Line = dynamic(() => import('react-chartjs-2').then(mod => mod.Line), {
  ssr: false,
  loading: () => <div>Loading chart...</div>
});

export const PerformanceChart = ({ data }: { data: any }) => {
  const chartData = {
    labels: data.timestamps,
    datasets: [
      {
        label: 'Performance',
        data: data.values,
        borderColor: 'rgba(75,192,192,1)',
        fill: false,
      },
    ],
  };
  return <Line data={chartData} />;
}; 