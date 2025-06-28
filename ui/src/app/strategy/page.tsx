'use client';

import React from 'react';
import { Layout } from '../../components/layout/Layout';
import { StrategyList } from '../../components/strategy/StrategyList';

export default function StrategyPage() {
  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Strategy</h1>
          <p className="text-gray-600">Explore available trading strategies</p>
        </div>

        <StrategyList />
      </div>
    </Layout>
  );
}
