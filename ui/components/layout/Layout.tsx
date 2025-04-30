import React from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';

interface LayoutProps {
  children: React.ReactNode;
}

const Layout = ({ children }: LayoutProps) => {
  const router = useRouter();

  const isActive = (path: string) => {
    return router.pathname === path;
  };

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <div className="w-64 bg-white border-r border-gray-200">
        <div className="p-6">
          <h1 className="text-2xl font-bold text-gray-800 mb-8">DeepAlpha Research</h1>
          <nav className="space-y-1">
            <Link 
              href="/"
              className={`flex items-center px-4 py-3 text-sm font-medium rounded-md transition-colors ${
                isActive('/') 
                  ? 'bg-blue-50 text-blue-700 border-l-4 border-blue-500' 
                  : 'text-gray-600 hover:bg-gray-100 border-l-4 border-transparent'
              }`}
            >
              Home
            </Link>
            <Link 
              href="/ohlcv"
              className={`flex items-center px-4 py-3 text-sm font-medium rounded-md transition-colors ${
                isActive('/ohlcv') 
                  ? 'bg-blue-50 text-blue-700 border-l-4 border-blue-500' 
                  : 'text-gray-600 hover:bg-gray-100 border-l-4 border-transparent'
              }`}
            >
              OHLCV Analysis
            </Link>
            <Link 
              href="/experiments"
              className={`flex items-center px-4 py-3 text-sm font-medium rounded-md transition-colors ${
                isActive('/experiments') 
                  ? 'bg-blue-50 text-blue-700 border-l-4 border-blue-500' 
                  : 'text-gray-600 hover:bg-gray-100 border-l-4 border-transparent'
              }`}
            >
              Experiments
            </Link>
          </nav>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          {children}
        </div>
      </div>
    </div>
  );
};

export default Layout; 