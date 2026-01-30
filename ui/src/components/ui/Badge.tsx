'use client';

import React from 'react';

type BadgeVariant = 'status' | 'type' | 'consistent';

type BadgePropsBase = {
  variant: BadgeVariant;
  children?: React.ReactNode;
  className?: string;
};

type BadgeStatusProps = BadgePropsBase & {
  variant: 'status';
  status: string;
  shimmer?: boolean;
};

type BadgeTypeProps = BadgePropsBase & {
  variant: 'type';
  type: string;
};

type BadgeConsistentProps = BadgePropsBase & {
  variant: 'consistent';
  value: boolean | null;
};

export type BadgeProps = BadgeStatusProps | BadgeTypeProps | BadgeConsistentProps;

function getStatusClasses(status: string): string {
  const lower = status.toLowerCase();
  if (lower === 'success') return 'bg-green-100 text-green-800';
  if (lower === 'running' || lower === 'downloading') return 'bg-yellow-100 text-yellow-800';
  if (lower === 'failed') return 'bg-red-100 text-red-800';
  return 'bg-gray-100 text-gray-800';
}

function getTypeClasses(type: string): string {
  const lower = type.toLowerCase();
  if (lower === 'new') return 'bg-blue-100 text-blue-800';
  if (lower === 'reused') return 'bg-yellow-100 text-yellow-800';
  if (lower === 'extended') return 'bg-indigo-100 text-indigo-800';
  return 'bg-gray-100 text-gray-800';
}

function getConsistentClasses(value: boolean | null): string {
  if (value === null) return 'bg-gray-100 text-gray-800';
  if (value === true) return 'bg-green-100 text-green-800';
  return 'bg-red-100 text-red-800';
}

function getBadgeContent(props: BadgeProps): React.ReactNode {
  if (props.children !== undefined) return props.children;
  if (props.variant === 'status') return props.status;
  if (props.variant === 'type') return props.type;
  if (props.variant === 'consistent') {
    if (props.value === null) return 'N/A';
    return props.value ? 'Yes' : 'No';
  }
  return null;
}

export const Badge: React.FC<BadgeProps> = (props) => {
  const baseClass = 'inline-flex px-2 py-1 text-xs font-semibold rounded-full';
  let variantClass: string;

  if (props.variant === 'status') {
    variantClass = getStatusClasses(props.status);
  } else if (props.variant === 'type') {
    variantClass = getTypeClasses(props.type);
  } else {
    variantClass = getConsistentClasses(props.value);
  }

  const shimmerClass =
    props.variant === 'status' && props.shimmer === true ? ' shimmer' : '';
  const className = [baseClass, variantClass, shimmerClass, props.className ?? '']
    .filter(Boolean)
    .join(' ');

  return <span className={className}>{getBadgeContent(props)}</span>;
};
