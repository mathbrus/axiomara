'use client';

import React, { useState } from 'react';
import { format } from 'date-fns';
import { OHLCVModel } from '@/types/api-types';
import { Button } from '@/components/ui/Button';
import { Loading } from '@/components/ui/Loading';

interface DataDisplayProps {
  data: OHLCVModel[] | undefined;
  loading: boolean;
  error?: string;
}

export const DataDisplay: React.FC<DataDisplayProps> = ({
  data,
  loading,
  error,
}) => {
  const [viewMode, setViewMode] = useState<'table' | 'json'>('table');

  if (loading) {
    return <Loading text="Fetching OHLCV data..." />;
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <p className="text-red-800">Error fetching data: {error}</p>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-md p-8 text-center">
        <p className="text-gray-600">No OHLCV data found. Try adjusting your query parameters.</p>
      </div>
    );
  }

  const formatTimestamp = (timestamp: string) => {
    try {
      return format(new Date(timestamp), 'yyyy-MM-dd HH:mm:ss');
    } catch {
      return timestamp;
    }
  };

  const formatNumber = (num: number) => {
    return new Intl.NumberFormat('en-US', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 8,
    }).format(num);
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg">
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-medium text-gray-900">
            OHLCV Data ({data.length} records)
          </h3>

          <div className="flex space-x-2">
            <Button
              onClick={() => setViewMode('table')}
              variant={viewMode === 'table' ? 'primary' : 'secondary'}
              className="text-sm"
            >
              Table View
            </Button>
            <Button
              onClick={() => setViewMode('json')}
              variant={viewMode === 'json' ? 'primary' : 'secondary'}
              className="text-sm"
            >
              JSON View
            </Button>
          </div>
        </div>
      </div>

      <div className="p-6">
        {viewMode === 'table' ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Timestamp
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Open
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    High
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Low
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Close
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Volume
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {data.slice(0, 100).map((record, index) => (
                  <tr key={index} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatTimestamp(record.timestamp)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatNumber(record.open)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatNumber(record.high)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatNumber(record.low)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatNumber(record.close)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatNumber(record.volume)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {data.length > 100 && (
              <p className="text-sm text-gray-600 mt-4 text-center">
                Showing first 100 records of {data.length} total records
              </p>
            )}
          </div>
        ) : (
          <div className="bg-gray-50 border border-gray-200 rounded-md p-4">
            <pre className="text-sm text-gray-800 overflow-x-auto">
              {JSON.stringify(data.slice(0, 10), null, 2)}
              {data.length > 10 && (
                <span className="text-gray-500">
                  {'\n\n... and ' + (data.length - 10) + ' more records'}
                </span>
              )}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
};
