import React from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';

interface LayoutProps {
  children: React.ReactNode;
}

const Layout = ({ children }: LayoutProps) => {
  const router = useRouter();

  const isActive = (path: string) => router.pathname === path;

  return (
    <div className="min-h-screen bg-gray-50 flex">
      <div className="w-64 bg-white border-r border-gray-200">
        <div className="p-4">
          <h1 className="text-xl font-bold text-gray-800 mb-6">DeepAlpha Research</h1>
          <nav className="space-y-2">
            <Link 
              href="/"
              className={`block px-3 py-2 text-sm rounded ${
                isActive('/') ? 'bg-blue-50 text-blue-700' : 'text-gray-600 hover:bg-gray-50'
              }`}
            >
              Home
            </Link>
            <Link 
              href="/ohlcv"
              className={`block px-3 py-2 text-sm rounded ${
                isActive('/ohlcv') ? 'bg-blue-50 text-blue-700' : 'text-gray-600 hover:bg-gray-50'
              }`}
            >
              OHLCV Data
            </Link>
            <Link 
              href="/experiments"
              className={`block px-3 py-2 text-sm rounded ${
                isActive('/experiments') ? 'bg-blue-50 text-blue-700' : 'text-gray-600 hover:bg-gray-50'
              }`}
            >
              Experiments
            </Link>
          </nav>
        </div>
      </div>

      <div className="flex-1">
        <div className="max-w-7xl mx-auto px-4 py-6">
          {children}
        </div>
      </div>
    </div>
  );
};

export default Layout; 