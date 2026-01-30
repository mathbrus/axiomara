'use client';

import React from 'react';
import Image from 'next/image';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, TrendingUp, BarChart3, Terminal } from 'lucide-react';

import type { LucideIcon } from 'lucide-react';

const navigation: { name: string; href: string; icon: LucideIcon }[] = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { name: 'Strategy', href: '/strategy', icon: TrendingUp },
  { name: 'Market Data', href: '/market_data', icon: BarChart3 },
  { name: 'Agent', href: '/agent', icon: Terminal },
];

export const Sidebar: React.FC = () => {
  const pathname = usePathname();
  const isSubpage = !navigation.some((item) => pathname === item.href);

  return (
    <div
      className={`w-52 min-w-[12rem] bg-base min-h-screen p-3 transition-[filter,opacity] duration-200 ${
        isSubpage ? 'blur-sm opacity-70' : ''
      }`}
    >
      <div className="mb-6 flex justify-center">
        <Image
          src="/logo.svg"
          alt="DeepAlphaResearch.ai"
          width={160}
          height={80}
          className="h-20 w-auto max-w-full object-contain rounded-xl"
        />
      </div>

      <nav className="space-y-1">
        {navigation.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href || pathname.startsWith(item.href + '/');
          return (
            <Link
              key={item.name}
              href={item.href}
              className={`flex items-center px-3 py-2 text-xs font-medium rounded-md transition-colors ${
                isActive
                  ? 'bg-secondary text-white'
                  : 'text-white/70 hover:bg-white/10 hover:text-white'
              }`}
            >
              <Icon size={18} className="mr-2 shrink-0 text-current" />
              {item.name}
              {isActive && (
                <span className="cursor-blink ml-0.5 inline-block flex-shrink-0" aria-hidden>
                  |
                </span>
              )}
            </Link>
          );
        })}
      </nav>
    </div>
  );
};
