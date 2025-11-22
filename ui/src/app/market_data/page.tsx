'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { MarketDataList } from '@/components/market_data/MarketDataList';
import { Button } from '@/components/ui';

export default function MarketDataPage() {
  const router = useRouter();

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Market Data</h1>
          <p className="text-gray-600">View all available market data objects</p>
        </div>
        <Button
          onClick={() => router.push('/market_data/create')}
          variant="primary"
        >
          Create Market Data
        </Button>
      </div>

      <MarketDataList />
    </div>
  );
}
