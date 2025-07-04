'use client';

import React from 'react';

export const Header: React.FC = () => {
  return (
    <header className="bg-white shadow-sm border-b border-gray-200 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center">
          <h2 className="text-lg font-semibold text-gray-900">DeepAlpha Research.ai</h2>
        </div>

        <div className="flex items-center space-x-4">
          <div className="text-sm text-gray-600">
            <span>Welcome, </span>
            <span className="font-medium">Researcher</span>
          </div>
          <div className="w-8 h-8 bg-gray-300 rounded-full flex items-center justify-center">
            <span className="text-sm font-medium text-gray-700">R</span>
          </div>
        </div>
      </div>
    </header>
  );
};
