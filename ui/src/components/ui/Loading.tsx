'use client';

import React from 'react';
import { LoadingDisplayProps } from '@/types/component-props';

export const Loading: React.FC<LoadingDisplayProps> = ({
  size = 'medium',
  text,
}) => {
  const sizeClasses = {
    small: 'w-4 h-4',
    medium: 'w-8 h-8',
    large: 'w-12 h-12',
  };

  return (
    <div className="flex flex-col items-center justify-center">
      <div
        className={`${sizeClasses[size]} border-2 border-surface-border border-t-accent rounded-full animate-spin`}
      />
      {text && (
        <p className="mt-2 text-sm text-text-muted">{text}</p>
      )}
    </div>
  );
};
