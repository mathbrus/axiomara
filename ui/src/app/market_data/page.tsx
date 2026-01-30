'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { MarketDataList } from '@/components/market_data/MarketDataList';
import { MarketDataChart } from '@/components/market_data/MarketDataChart';
import { MasterMarketDataModel } from '@/types/api-types';
import { Button } from '@/components/ui';

export default function MarketDataPage() {
  const router = useRouter();
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [selectedMarketData, setSelectedMarketData] = useState<MasterMarketDataModel[]>([]);

  const handleToggleSelection = (id: string) => {
    setSelectedIds((prev) => {
      const newSelected = prev.includes(id)
        ? prev.filter((selectedId) => selectedId !== id)
        : [...prev, id];
      return newSelected;
    });
  };

  const handleSelectionChange = (selected: MasterMarketDataModel[]) => {
    setSelectedMarketData(selected);
  };

  const handleClearAll = () => {
    setSelectedIds([]);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-text-muted">Analyse market data objects</p>
        </div>

        <Button
          onClick={() => router.push('/market_data/create')}
          variant="primary"
        >
          Create Market Data
        </Button>
      </div>

      <MarketDataChart selectedMarketData={selectedMarketData} onClearAll={handleClearAll} />

      <MarketDataList
        selectedIds={selectedIds}
        onToggleSelection={handleToggleSelection}
        onSelectionChange={handleSelectionChange}
      />
    </div>
  );
}
