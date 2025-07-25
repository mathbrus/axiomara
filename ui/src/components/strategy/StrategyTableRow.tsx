'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { StrategyTableRowProps } from '@/types/component-props';

export const StrategyTableRow: React.FC<StrategyTableRowProps> = ({ strategyName }) => {
  const router = useRouter();

  const handlePlay = () => {
    router.push(`/experiment?strategy=${encodeURIComponent(strategyName)}`);
  };

  return (
    <tr className="hover:bg-gray-50 transition-colors duration-150">
      <td className="px-6 py-4 whitespace-nowrap">
        <div className="text-sm font-medium text-gray-900">
          {strategyName}
        </div>
      </td>
      <td className="px-6 py-4 whitespace-nowrap">
        <button
          onClick={handlePlay}
          className="inline-flex items-center px-3 py-1.5 border border-transparent text-xs font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors duration-150"
          title={`Create experiment with ${strategyName}`}
        >
          <span className="mr-1">▶</span>
        </button>
      </td>
    </tr>
  );
};
