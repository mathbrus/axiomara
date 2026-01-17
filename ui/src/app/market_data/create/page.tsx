'use client';

import React from 'react';
import { MarketDataForm } from '@/components/market_data/MarketDataForm';

export default function CreateMarketDataPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Create Market Data</h1>
        <p className="text-gray-600">
          Create a new market data object by specifying exchange, pair, time range, and interval
        </p>
      </div>

      <MarketDataForm />
    </div>
  );
}
