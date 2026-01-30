'use client';

import React from 'react';
import { StrategiesList } from '@/components/strategy/StrategiesList';

export default function StrategyPage() {
  return (
    <div className="space-y-6">
      <div>
        <p className="text-text-muted">Browse and inspect available trading strategies</p>
      </div>

      <StrategiesList />
    </div>
  );
}
