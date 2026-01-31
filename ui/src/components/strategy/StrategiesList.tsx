'use client';

import React from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { getStrategies } from '@/services/strategies';
import { StrategiesModel } from '@/types/api-types';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Loading } from '@/components/ui/Loading';

export const StrategiesList: React.FC = () => {
  const router = useRouter();
  const queryClient = useQueryClient();

  const {
    data: strategies,
    isLoading: loading,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: ['strategies'],
    queryFn: getStrategies,
  });

  const handleRefresh = async () => {
    await refetch();
    queryClient.invalidateQueries({ queryKey: ['strategies'] });
  };

  const handleRowClick = (strategy: StrategiesModel) => {
    router.push(
      `/strategy/${encodeURIComponent(strategy.name)}/${encodeURIComponent(strategy.version)}`
    );
  };

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleString();
    } catch {
      return dateString;
    }
  };

  return (
    <div className="space-y-6">
      <Card overflowHidden padding="none">
        <Card.Header>
          <div className="flex items-center gap-3">
            <Card.Header.Title>Strategies</Card.Header.Title>
          </div>
          <Button
            onClick={handleRefresh}
            disabled={isFetching}
            variant="ghost"
            className="p-2"
            title="Refresh strategies"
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
        </Card.Header>

        {/* Content area */}
        {loading ? (
          <div className="p-8">
            <Loading text="Loading strategies..." />
          </div>
        ) : error ? (
          <div className="p-4">
            <div className="bg-red-50 border border-red-100 rounded-md p-4">
              <p className="text-red-800">
                Error loading strategies: {error?.message || 'Unknown error'}
              </p>
            </div>
          </div>
        ) : !strategies || strategies.length === 0 ? (
          <div className="p-8 text-center">
            <p className="text-text-muted">No strategies found.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-surface-border">
              <thead className="bg-card-header">
                <tr>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Strategy Name
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Version
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Description
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Created At
                  </th>
                  <th className="px-5 py-2 text-left text-xs font-medium text-text-muted uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-card divide-y divide-surface-border">
                {strategies.map((strategy: StrategiesModel) => (
                  <tr
                    key={strategy.id}
                    onClick={() => handleRowClick(strategy)}
                    className="cursor-pointer hover:bg-surface-border/20 transition-colors duration-150"
                  >
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text" onClick={(e) => e.stopPropagation()}>
                      <Link
                        href={`/strategy/${encodeURIComponent(strategy.name)}/${encodeURIComponent(strategy.version)}`}
                        className="text-accent hover:underline font-mono"
                      >
                        {strategy.name}
                      </Link>
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text font-mono">
                      {strategy.version}
                    </td>
                    <td className="px-5 py-3 text-sm text-text max-w-xs truncate">
                      {strategy.description || '—'}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text">
                      {formatDate(strategy.created_at)}
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-sm text-text" onClick={(e) => e.stopPropagation()}>
                      <Button
                        onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                          e.stopPropagation();
                          router.push(
                            `/dashboard/experiment/launch?strategy_name=${encodeURIComponent(strategy.name)}&strategy_version=${encodeURIComponent(strategy.version)}`
                          );
                        }}
                        variant="secondary"
                        className="px-3 py-1 text-xs"
                        title="Create experiment"
                      >
                        Create Experiment
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
};
