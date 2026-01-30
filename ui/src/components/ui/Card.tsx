'use client';

import React from 'react';

const paddingClasses = {
  none: 'p-0',
  medium: 'p-6',
  large: 'p-8',
} as const;

interface CardProps {
  children: React.ReactNode;
  className?: string;
  padding?: 'none' | 'medium' | 'large';
  overflowHidden?: boolean;
}

interface CardHeaderProps {
  children: React.ReactNode;
  className?: string;
}

interface CardHeaderTitleProps {
  children: React.ReactNode;
  className?: string;
}

interface CardComponent extends React.FC<CardProps> {
  Header: React.FC<CardHeaderProps> & { Title: React.FC<CardHeaderTitleProps> };
}

const CardHeaderTitle: React.FC<CardHeaderTitleProps> = ({
  children,
  className = '',
}) => (
  <h2
    className={`text-sm font-medium text-text-muted uppercase tracking-wider font-mono ${className}`.trim()}
  >
    {children}
  </h2>
);

const CardHeader: React.FC<CardHeaderProps> = ({
  children,
  className = '',
}) => (
  <div
    className={`flex items-center justify-between px-5 py-3 bg-card-header border-b border-surface-border border-l-2 border-l-secondary ${className}`.trim()}
  >
    {children}
  </div>
);

export const Card: CardComponent = ({
  children,
  className = '',
  padding = 'medium',
  overflowHidden = false,
}) => {
  const baseClasses =
    'bg-card border border-surface-border rounded-lg shadow-sm';
  const paddingClass = paddingClasses[padding];
  const overflowClass = overflowHidden ? 'overflow-hidden' : '';
  return (
    <div
      className={`${baseClasses} ${paddingClass} ${overflowClass} ${className}`.trim()}
    >
      {children}
    </div>
  );
};

(CardHeader as CardComponent['Header']).Title = CardHeaderTitle;
Card.Header = CardHeader as CardComponent['Header'];
