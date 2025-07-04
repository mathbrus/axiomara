'use client';

import React from 'react';
import { StrategyCard } from '@/components/strategy/StrategyCard';
import { Strategy } from '@/types/strategy-types';

// Static strategy data for MVP
const strategies: Strategy[] = [
  {
    id: 'sma',
    name: 'Simple Moving Average',
    description: 'A basic trend-following strategy using moving average crossovers',
    module: 'strategies.simple_moving_average',
    className: 'SimpleMovingAverage',
    parameters: {
      short_window: [10, 20, 30],
      long_window: [50, 100, 200],
    },
    category: 'Trend Following',
    complexity: 'Beginner',
    risk_level: 'Medium',
  },
  {
    id: 'rsi',
    name: 'Relative Strength Index',
    description: 'Momentum oscillator that measures the speed and change of price movements',
    module: 'strategies.rsi_strategy',
    className: 'RSIStrategy',
    parameters: {
      period: [14, 21, 30],
      overbought: [70, 75, 80],
      oversold: [20, 25, 30],
    },
    category: 'Mean Reversion',
    complexity: 'Intermediate',
    risk_level: 'Medium',
  },
  {
    id: 'bollinger',
    name: 'Bollinger Bands',
    description: 'Volatility indicator using standard deviation bands around a moving average',
    module: 'strategies.bollinger_bands',
    className: 'BollingerBandsStrategy',
    parameters: {
      period: [20, 30, 50],
      std_dev: [2, 2.5, 3],
    },
    category: 'Mean Reversion',
    complexity: 'Intermediate',
    risk_level: 'Low',
  },
  {
    id: 'macd',
    name: 'MACD (Moving Average Convergence Divergence)',
    description: 'Trend-following momentum indicator showing relationship between two moving averages',
    module: 'strategies.macd_strategy',
    className: 'MACDStrategy',
    parameters: {
      fast_period: [12, 15, 20],
      slow_period: [26, 30, 35],
      signal_period: [9, 12, 15],
    },
    category: 'Trend Following',
    complexity: 'Advanced',
    risk_level: 'High',
  },
  {
    id: 'grid',
    name: 'Grid Trading',
    description: 'Automated trading strategy that places buy and sell orders at regular intervals',
    module: 'strategies.grid_trading',
    className: 'GridTradingStrategy',
    parameters: {
      grid_levels: [10, 20, 50],
      grid_spacing: [0.5, 1, 2],
      investment_per_level: [100, 200, 500],
    },
    category: 'Arbitrage',
    complexity: 'Advanced',
    risk_level: 'Medium',
  },
];

export const StrategyList: React.FC = () => {
  return (
    <div className="space-y-6">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Available Strategies</h2>
        <p className="text-gray-600">
          Browse and explore the available trading strategies. Click on any strategy to see detailed information.
        </p>
      </div>

      <div className="grid gap-6">
        {strategies.map((strategy) => (
          <StrategyCard key={strategy.id} strategy={strategy} />
        ))}
      </div>
    </div>
  );
};
