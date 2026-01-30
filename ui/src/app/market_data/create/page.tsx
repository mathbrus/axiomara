'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { MarketDataForm } from '@/components/market_data/MarketDataForm';
import { Button } from '@/components/ui';

export default function CreateMarketDataPage() {
  const router = useRouter();

  const handleBack = () => {
    router.push('/market_data');
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button onClick={handleBack} variant="ghost" className="flex items-center gap-2">
          <svg
            className="w-4 h-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M15 19l-7-7 7-7"
            />
          </svg>
          Back
        </Button>
      </div>
      <MarketDataForm />
    </div>
  );
}
