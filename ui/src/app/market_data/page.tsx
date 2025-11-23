'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { MarketDataList } from '@/components/market_data/MarketDataList';
import { Button } from '@/components/ui';

export default function MarketDataPage() {
  const router = useRouter();

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-end">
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
