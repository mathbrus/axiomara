'use client';

import React from 'react';
import { StrategyParameter } from '@/types/api-types';
import { ArrayInput } from './ArrayInput';

interface StrategyParameterInputProps {
  parameter: StrategyParameter;
  value: (string | number | boolean)[];
  onChange: (value: (string | number | boolean)[]) => void;
  error?: string;
  className?: string;
  numberOfTrials?: number;
}

export const StrategyParameterInput: React.FC<StrategyParameterInputProps> = ({
  parameter,
  value,
  onChange,
  error,
  className = '',
  numberOfTrials = 1,
}) => {

  const renderInput = () => {
    switch (parameter.param_type.toLowerCase()) {
      case 'number':
        return (
          <ArrayInput
            value={value as (string | number)[]}
            onChange={(newValue) => onChange(newValue as (string | number | boolean)[])}
            placeholder={`Enter ${parameter.name}`}
            itemType="number"
            className="w-full"
            fixedLength={numberOfTrials}
          />
        );

      case 'string':
        return (
          <ArrayInput
            value={value as (string | number)[]}
            onChange={(newValue) => onChange(newValue as (string | number | boolean)[])}
            placeholder={`Enter ${parameter.name}`}
            itemType="string"
            className="w-full"
            fixedLength={numberOfTrials}
          />
        );

      case 'boolean':
        return (
          <div className="space-y-2">
            {Array.from({ length: numberOfTrials }, (_, index) => (
              <div key={index} className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id={`${parameter.name}-${index}`}
                  checked={Array.isArray(value) && value[index] === true}
                  onChange={(e) => {
                    const newValue = [...(value as boolean[])];
                    newValue[index] = e.target.checked;
                    onChange(newValue as (string | number | boolean)[]);
                  }}
                  className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                />
                <label htmlFor={`${parameter.name}-${index}`} className="text-sm text-gray-700">
                  Trial {index + 1}: Enable {parameter.name}
                </label>
              </div>
            ))}
          </div>
        );

      case 'array':
        return (
          <ArrayInput
            value={value as (string | number)[]}
            onChange={onChange as (value: (string | number)[]) => void}
            placeholder="Enter array item"
            itemType="string"
            className="w-full"
            fixedLength={numberOfTrials}
          />
        );

      default:
        return (
          <ArrayInput
            value={value as (string | number)[]}
            onChange={(newValue) => onChange(newValue as (string | number | boolean)[])}
            placeholder={`Enter ${parameter.name}`}
            itemType="string"
            className="w-full"
            fixedLength={numberOfTrials}
          />
        );
    }
  };

  return (
    <div className={`bg-white border border-gray-200 rounded-md p-4 ${className}`}>
      <div className="flex items-center justify-between mb-2">
        <label className="font-medium text-gray-700 text-sm">
          {parameter.name}
          {parameter.required && <span className="text-red-500 ml-1">*</span>}
        </label>
        <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded-full">
          {parameter.param_type}
        </span>
      </div>

      <p className="text-gray-600 text-sm mb-3">{parameter.description}</p>

      {parameter.default_value !== null && parameter.default_value !== undefined && (
        <p className="text-xs text-gray-500 mb-3">
          <span className="font-medium">Default:</span> {String(parameter.default_value)}
        </p>
      )}

      <div className="space-y-2">
        {renderInput()}

        {error && (
          <p className="text-red-600 text-xs">{error}</p>
        )}
      </div>
    </div>
  );
};
