'use client';

import React from 'react';
import { useExperimentForm } from '@/hooks/useExperimentForm';
import { Button, Input, StrategyParameterInput } from '@/components/ui';

export const ExperimentForm: React.FC = () => {
  const {
    formData,
    updateExperimentField,
    updateStrategyField,
    updateTradingField,
    updateTimeField,
    updateSystemField,
    updateDataField,
    updateStrategyParameter,
    submitForm,
    isSubmitting,
    isSuccess,
    error,
    strategyLoading,
    strategyData,
    parameterErrors,
  } = useExperimentForm();

  // Check if strategy is pre-selected from URL
  const isStrategyPreselected = !!formData.strategy.name;

  // Check if there are any parameter validation errors
  const hasParameterErrors = Object.keys(parameterErrors).length > 0;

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

        {strategyLoading && (
          <div className="text-center text-gray-500 py-4">
            <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto mb-2"></div>
            Loading strategy parameters...
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Strategy Name
            </label>
            {isStrategyPreselected ? (
              <div className="px-3 py-2 bg-gray-100 border border-gray-300 rounded-md text-gray-600">
                {formData.strategy.name}
              </div>
            ) : (
              <Input
                label="Strategy Name"
                value={formData.strategy.name}
                onChange={(value) => updateStrategyField('name', value)}
                placeholder="ExampleStrategy"
                required
              />
            )}
          </div>
        </div>

        {strategyData && (
          <div className="mt-6">
            <h4 className="text-md font-medium text-gray-900 mb-3">Strategy Parameters</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {strategyData.parameters.map((parameter) => (
                <StrategyParameterInput
                  key={parameter.name}
                  parameter={parameter}
                  value={formData.strategy.parameters[parameter.name]}
                  onChange={(value) => updateStrategyParameter(parameter.name, value)}
                  error={parameterErrors[parameter.name]}
                  numberOfTrials={Number(formData.experiment.number_of_trials)}
                />
              ))}
            </div>

            {/* Parameter Summary */}
            <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
              <p className="text-sm text-blue-800">
                <span className="font-medium">Parameters configured:</span> {strategyData.parameters.length} total
                {strategyData.parameters.filter(p => p.required).length > 0 && (
                  <span className="ml-2">
                    ({strategyData.parameters.filter(p => p.required).length} required)
                  </span>
                )}
              </p>
            </div>
          </div>
        )}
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
          <div className="space-y-2">
            {error && (
              <p className="text-red-600 text-sm">Error: {error}</p>
            )}
            {hasParameterErrors && (
              <div className="text-red-600 text-sm">
                <p className="font-medium">Please fix the following parameter errors:</p>
                <ul className="list-disc list-inside mt-1 space-y-1">
                  {Object.entries(parameterErrors).map(([paramName, errorMessage]) => (
                    <li key={paramName}>
                      <span className="font-medium">{paramName}:</span> {errorMessage}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {isSuccess && (
              <p className="text-green-600 text-sm">Experiment started successfully!</p>
            )}
          </div>

          <Button
            type="submit"
            disabled={isSubmitting || hasParameterErrors}
            className="min-w-[120px]"
          >
            {isSubmitting ? 'Starting...' : 'Start Experiment'}
          </Button>
        </div>
      </div>
    </form>
  );
};
