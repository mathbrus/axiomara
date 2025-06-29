'use client';

import React from 'react';
import { useExperimentForm } from '@/hooks/useExperimentForm';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';

export const ExperimentForm: React.FC = () => {
  const {
    formData,
    updateExperimentField,
    updateStrategyField,
    updateTradingField,
    updateTimeField,
    updateSystemField,
    updateDataField,
    submitForm,
    isSubmitting,
    isSuccess,
    error,
  } = useExperimentForm();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    submitForm();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-8">
      {/* Experiment Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Experiment Details</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label="Experiment ID"
            value={formData.experiment.id}
            onChange={(value) => updateExperimentField('id', value)}
            placeholder="my_experiment2"
            required
          />
          <Input
            label="Number of Trials"
            type="number"
            value={formData.experiment.number_of_trials}
            onChange={(value) => updateExperimentField('number_of_trials', parseInt(value) || 0)}
            min={1}
            required
          />
        </div>
      </div>

      {/* Strategy Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Strategy Configuration</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label="Module"
            value={formData.strategy.module}
            onChange={(value) => updateStrategyField('module', value)}
            placeholder="strategies_implementation.example_strategy"
            required
          />
          <Input
            label="Strategy Name"
            value={formData.strategy.name}
            onChange={(value) => updateStrategyField('name', value)}
            placeholder="ExampleStrategy"
            required
          />
        </div>
      </div>

      {/* Trading Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Trading Configuration</h3>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Exchanges
            </label>
            <select
              value={formData.trading.exchanges[0]}
              onChange={(e) => updateTradingField('exchanges', [e.target.value])}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="binance">Binance</option>
              <option value="bitfinex">Bitfinex</option>
              <option value="coinbase">Coinbase</option>
              <option value="kraken">Kraken</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Trading Pairs
            </label>
            <select
              value={formData.trading.pairs[0]}
              onChange={(e) => updateTradingField('pairs', [e.target.value])}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="BTC/USDT">BTC/USDT</option>
              <option value="ETH/USDT">ETH/USDT</option>
              <option value="ADA/USDT">ADA/USDT</option>
            </select>
          </div>

          {/* Initial Investment for Binance */}
          <div className="border border-gray-200 rounded-md p-4">
            <h4 className="text-md font-medium text-gray-900 mb-3">Initial Investment - Binance</h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Input
                label="Initial USDT"
                type="number"
                value={formData.trading.initial_investment.binance.USDT}
                onChange={(value) => updateTradingField('initial_investment', {
                  ...formData.trading.initial_investment,
                  binance: {
                    ...formData.trading.initial_investment.binance,
                    USDT: parseFloat(value) || 0,
                  },
                })}
                min={0}
                step={0.01}
              />
              <Input
                label="Initial BTC"
                type="number"
                value={formData.trading.initial_investment.binance.BTC}
                onChange={(value) => updateTradingField('initial_investment', {
                  ...formData.trading.initial_investment,
                  binance: {
                    ...formData.trading.initial_investment.binance,
                    BTC: parseFloat(value) || 0,
                  },
                })}
                min={0}
                step={0.000001}
              />
              <Input
                label="Initial ETH"
                type="number"
                value={formData.trading.initial_investment.binance.ETH}
                onChange={(value) => updateTradingField('initial_investment', {
                  ...formData.trading.initial_investment,
                  binance: {
                    ...formData.trading.initial_investment.binance,
                    ETH: parseFloat(value) || 0,
                  },
                })}
                min={0}
                step={0.000001}
              />
            </div>
          </div>

          {/* Initial Investment for Bitfinex */}
          <div className="border border-gray-200 rounded-md p-4">
            <h4 className="text-md font-medium text-gray-900 mb-3">Initial Investment - Bitfinex</h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Input
                label="Initial USDT"
                type="number"
                value={formData.trading.initial_investment.bitfinex.USDT}
                onChange={(value) => updateTradingField('initial_investment', {
                  ...formData.trading.initial_investment,
                  bitfinex: {
                    ...formData.trading.initial_investment.bitfinex,
                    USDT: parseFloat(value) || 0,
                  },
                })}
                min={0}
                step={0.01}
              />
              <Input
                label="Initial BTC"
                type="number"
                value={formData.trading.initial_investment.bitfinex.BTC}
                onChange={(value) => updateTradingField('initial_investment', {
                  ...formData.trading.initial_investment,
                  bitfinex: {
                    ...formData.trading.initial_investment.bitfinex,
                    BTC: parseFloat(value) || 0,
                  },
                })}
                min={0}
                step={0.000001}
              />
              <Input
                label="Initial ETH"
                type="number"
                value={formData.trading.initial_investment.bitfinex.ETH}
                onChange={(value) => updateTradingField('initial_investment', {
                  ...formData.trading.initial_investment,
                  bitfinex: {
                    ...formData.trading.initial_investment.bitfinex,
                    ETH: parseFloat(value) || 0,
                  },
                })}
                min={0}
                step={0.000001}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Time Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Time Configuration</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label="Start Time"
            type="text"
            value={formData.time.start}
            onChange={(value) => updateTimeField('start', value)}
            placeholder="2025-03-12T00:00:00Z"
            required
          />
          <Input
            label="End Time"
            type="text"
            value={formData.time.end}
            onChange={(value) => updateTimeField('end', value)}
            placeholder="2025-03-12T10:00:00Z"
            required
          />
          <Input
            label="Candle Interval"
            value={formData.time.candle_interval}
            onChange={(value) => updateTimeField('candle_interval', value)}
            placeholder="1m"
            required
          />
          <Input
            label="Backtesting Cycle Window (ms)"
            type="number"
            value={formData.time.backtesting_cycle_window}
            onChange={(value) => updateTimeField('backtesting_cycle_window', parseInt(value) || 0)}
            min={0}
            required
          />
        </div>
      </div>

      {/* System Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">System Configuration</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label="Max Backtesting Cycles"
            type="number"
            value={formData.system.max_backtesting_cycles}
            onChange={(value) => updateSystemField('max_backtesting_cycles', parseInt(value) || 0)}
            min={1}
            required
          />
        </div>
      </div>

      {/* Data Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Data Configuration</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label="Data Consistency Margin"
            type="number"
            value={formData.data.data_consistency_margin}
            onChange={(value) => updateDataField('data_consistency_margin', parseFloat(value) || 0)}
            min={0}
            max={1}
            step={0.01}
            required
          />
        </div>
      </div>

      {/* Submit Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <div className="flex items-center justify-between">
          <div>
            {error && (
              <p className="text-red-600 text-sm">Error: {error}</p>
            )}
            {isSuccess && (
              <p className="text-green-600 text-sm">Experiment started successfully!</p>
            )}
          </div>

          <Button
            type="submit"
            disabled={isSubmitting}
            className="min-w-[120px]"
          >
            {isSubmitting ? 'Starting...' : 'Start Experiment'}
          </Button>
        </div>
      </div>
    </form>
  );
};
