'use client';

import React, { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getMarketData } from '@/services/market-data';
import { MasterMarketDataModel } from '@/types/api-types';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Loading } from '@/components/ui/Loading';

interface MarketDataListProps {
  selectedIds: string[];
  onToggleSelection: (id: string) => void;
  onSelectionChange?: (selected: MasterMarketDataModel[]) => void;
}

export const MarketDataList: React.FC<MarketDataListProps> = ({ selectedIds, onToggleSelection, onSelectionChange }) => {
  const {
    data: marketData,
    isLoading: loading,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: ['market-data'],
    queryFn: getMarketData,
  });

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleString();
    } catch {
      return dateString;
    }
  };

  const toggleSelection = (id: string) => {
    onToggleSelection(id);
  };

  // Compute selected objects and notify parent
  const selectedObjects = useMemo(() => {
    if (!marketData) return [];
    return marketData.filter((item) => selectedIds.includes(item.id));
  }, [marketData, selectedIds]);

  // Notify parent when selection changes
  React.useEffect(() => {
    if (onSelectionChange) {
      onSelectionChange(selectedObjects);
    }
  }, [selectedObjects, onSelectionChange]);

  const isSelected = (id: string) => selectedIds.includes(id);

  return (
    <div className="space-y-6">
      <div className="bg-white border border-surface-border rounded-lg shadow-sm overflow-hidden">
        {/* Header with refresh button - always visible */}
        <div className="flex items-center justify-between px-5 py-3 border-b border-surface-border">
          <div className="flex items-center gap-3">
            <h2 className="text-lg font-medium text-text">Market Data Objects</h2>
            {selectedIds.length > 0 && (
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                {selectedIds.length} selected
              </span>
            )}
          </div>
          <Button
            onClick={() => refetch()}
            disabled={isFetching}
            variant="ghost"
            className="p-2"
            title="Refresh market data"
          >
            <svg
              className={`w-5 h-5 ${isFetching ? 'animate-spin' : ''}`}
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
              />
            </svg>
          </Button>
        </div>

        {/* Content area - conditionally rendered */}
        {loading ? (
          <div className="p-8">
            <Loading text="Loading market data..." />
          </div>
        ) : error ? (
          <div className="p-4">
            <div className="bg-red-50 border border-red-100 rounded-md p-4">
              <p className="text-red-800">Error loading market data: {error?.message || 'Unknown error'}</p>
            </div>
          </div>
        ) : !marketData || marketData.length === 0 ? (
          <div className="p-8 text-center">
            <p className="text-text-muted">No market data found.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-surface-border">
              <thead className="bg-surface">
                <tr>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider w-12">
                    {/* Selection indicator column */}
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    ID
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Table ID
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Exchange
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Pair
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Interval
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Since
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Until
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Created At
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Rows Count
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Consistent
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-surface-border">
                {marketData.map((item: MasterMarketDataModel) => {
                  const selected = isSelected(item.id);
                  return (
                    <tr
                      key={item.id}
                      onClick={() => toggleSelection(item.id)}
                      className={`
                        cursor-pointer transition-colors duration-150
                        ${selected
                          ? 'bg-blue-50 hover:bg-blue-100'
                          : 'hover:bg-surface-border/20'
                        }
                      `}
                    >
                      <td className="px-5 py-3 whitespace-nowrap">
                        {selected && (
                          <svg
                            className="w-5 h-5 text-blue-600"
                            fill="currentColor"
                            viewBox="0 0 20 20"
                            xmlns="http://www.w3.org/2000/svg"
                          >
                            <path
                              fillRule="evenodd"
                              d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                              clipRule="evenodd"
                            />
                          </svg>
                        )}
                      </td>
                      <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                        {item.id}
                      </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {item.table_id}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {item.exchange}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {item.pair}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {item.candle_interval}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {formatDate(item.since)}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {formatDate(item.until)}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      <Badge variant="type" type={item.market_data_type} />
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      <Badge variant="status" status={item.status} />
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {formatDate(item.created_at)}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {item.rows_count_theoretical !== null ? item.rows_count_theoretical.toLocaleString() : 'N/A'}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      <Badge variant="consistent" value={item.is_consistent} />
                    </td>
                  </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
