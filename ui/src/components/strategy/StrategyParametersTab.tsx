'use client';

import React, { useMemo } from 'react';

interface StrategyParametersTabProps {
  parameters: string;
}

interface ParameterRow {
  name: string;
  type?: string;
  default?: string | number | boolean | null;
  description?: string;
}

function toDefaultValue(v: unknown): string | number | boolean | null | undefined {
  if (v === undefined || v === null) return v;
  if (typeof v === 'string' || typeof v === 'number' || typeof v === 'boolean') return v;
  if (typeof v === 'object') return undefined; // don't use objects as display default
  return undefined;
}

function normalizeParam(value: unknown): ParameterRow[] {
  if (value == null) {
    return [];
  }
  if (Array.isArray(value)) {
    return value.map((item) => {
      if (item && typeof item === 'object' && !Array.isArray(item)) {
        const obj = item as Record<string, unknown>;
        const rawDefault = obj.default_value ?? obj.default;
        return {
          name: String(obj.name ?? obj.parameter_name ?? '—'),
          type: obj.type != null ? String(obj.type) : obj.param_type != null ? String(obj.param_type) : undefined,
          default: toDefaultValue(rawDefault),
          description: obj.description != null ? String(obj.description) : undefined,
        };
      }
      return { name: String(item), type: undefined, default: undefined, description: undefined };
    });
  }
  if (typeof value === 'object') {
    return Object.entries(value as Record<string, unknown>).map(([key, val]) => ({
      name: key,
      type: undefined,
      default: toDefaultValue(val),
      description: undefined,
    }));
  }
  return [];
}

function formatValue(v: string | number | boolean | null | undefined): string {
  if (v === undefined || v === null) return '—';
  if (typeof v === 'boolean') return v ? 'true' : 'false';
  return String(v);
}

export const StrategyParametersTab: React.FC<StrategyParametersTabProps> = ({
  parameters,
}) => {
  const rows = useMemo(() => {
    if (!parameters || typeof parameters !== 'string' || parameters.trim() === '') {
      return null;
    }
    try {
      const parsed = JSON.parse(parameters) as unknown;
      const normalized = normalizeParam(parsed);
      return normalized.length > 0 ? normalized : null;
    } catch {
      return null;
    }
  }, [parameters]);

  if (rows === null) {
    return (
      <div className="flex items-center justify-center min-h-[200px]">
        <div className="text-center">
          <p className="text-gray-600">No parameters defined for this strategy.</p>
        </div>
      </div>
    );
  }

  const hasType = rows.some((r) => r.type != null);
  const hasDefault = rows.some((r) => r.default !== undefined && r.default !== null);
  const hasDescription = rows.some((r) => r.description != null);

  return (
    <div className="rounded-lg border border-gray-200 bg-white overflow-hidden">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Parameter
              </th>
              {hasType && (
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
              )}
              {hasDefault && (
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Default
                </th>
              )}
              {hasDescription && (
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Description
                </th>
              )}
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {rows.map((row, index) => (
              <tr key={index} className="hover:bg-gray-50 transition-colors">
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  {row.name}
                </td>
                {hasType && (
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                    {row.type ?? '—'}
                  </td>
                )}
                {hasDefault && (
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                    {formatValue(row.default)}
                  </td>
                )}
                {hasDescription && (
                  <td className="px-6 py-4 text-sm text-gray-600 max-w-md">
                    {row.description ?? '—'}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
