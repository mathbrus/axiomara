'use client';

import React from 'react';
import { useExperimentForm } from '@/hooks/useExperimentForm';
import { Button, Input, StrategyParameterInput } from '@/components/ui';
import { StrategyParameter } from '@/types/api-types';

interface ExperimentFormProps {
  onSuccess?: () => void;
}

export const ExperimentForm: React.FC<ExperimentFormProps> = ({ onSuccess }) => {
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
    validationError,
  } = useExperimentForm(onSuccess);

  // Check if strategy is pre-selected from URL
  const isStrategyPreselected = !!formData.strategy.name;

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
              {strategyData.parameters.map((parameter: StrategyParameter) => (
                <StrategyParameterInput
                  key={parameter.name}
                  parameter={parameter}
                  value={formData.strategy.parameters[parameter.name]}
                  onChange={(value) => updateStrategyParameter(parameter.name, value)}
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
              value={formData.trading.exchanges[0] || ''}
              onChange={(e) => updateTradingField('exchanges', [e.target.value])}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="" disabled>
                Select an exchange...
              </option>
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
            {/* Dynamic trading pairs input */}
            {formData.trading.pairs.map((pair, idx) => (
              <div key={idx} className="flex items-center mb-2 gap-2">
                <Input
                  label={idx === 0 ? undefined : ''}
                  value={pair}
                  onChange={(value) => {
                    const newPairs = [...formData.trading.pairs];
                    newPairs[idx] = value;
                    updateTradingField('pairs', newPairs);
                  }}
                  placeholder="e.g. BTC/USDT"
                  required
                />
                <Button
                  type="button"
                  onClick={() => {
                    const newPairs = formData.trading.pairs.filter((_, i) => i !== idx);
                    updateTradingField('pairs', newPairs);
                  }}
                  disabled={formData.trading.pairs.length === 1}
                  className="px-2 py-1 text-xs"
                  variant="secondary"
                >
                  Remove
                </Button>
              </div>
            ))}
            <Button
              type="button"
              onClick={() => updateTradingField('pairs', [...formData.trading.pairs, ''])}
              className="mt-2"
              variant="secondary"
            >
              Add Pair
            </Button>
          </div>

          {/* Initial Investment for Binance */}
          {/* DYNAMIC INITIAL INVESTMENT FIELDS START */}
          {formData.trading.exchanges.map((exchange) => {
            // Extract unique assets from pairs
            const assetSet = new Set<string>();
            formData.trading.pairs.forEach((pair) => {
              const [base, quote] = pair.split('/');
              if (base) assetSet.add(base.trim());
              if (quote) assetSet.add(quote.trim());
            });
            const assets = Array.from(assetSet);
            return (
              <div key={exchange} className="border border-gray-200 rounded-md p-4 mb-4">
                <h4 className="text-md font-medium text-gray-900 mb-3">Initial Investment - {exchange.charAt(0).toUpperCase() + exchange.slice(1)}</h4>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {assets.map((asset) => (
                    <Input
                      key={asset}
                      label={`Initial ${asset}`}
                      type="number"
                      value={formData.trading.initial_investment?.[exchange]?.[asset] ?? ''}
                      onChange={(value) => {
                        updateTradingField('initial_investment', {
                          ...formData.trading.initial_investment,
                          [exchange]: {
                            ...formData.trading.initial_investment[exchange],
                            [asset]: parseFloat(value) || 0,
                          },
                        });
                      }}
                      min={0}
                      step={0.000001}
                    />
                  ))}
                </div>
              </div>
            );
          })}
          {/* DYNAMIC INITIAL INVESTMENT FIELDS END */}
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
            required
          />
          <Input
            label="End Time"
            type="text"
            value={formData.time.end}
            onChange={(value) => updateTimeField('end', value)}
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
            {validationError && (
              <p className="text-red-600 text-sm">{validationError}</p>
            )}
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
