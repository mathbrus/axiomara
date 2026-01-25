'use client';

import React from 'react';

type TerminalVariant = 'code' | 'logs' | 'error';

export interface TerminalLine {
  text: string;
  className?: string;
}

interface TerminalOutputProps {
  content?: string;
  lines?: TerminalLine[];
  title?: string;
  variant?: TerminalVariant;
  showCopy?: boolean;
  onCopy?: () => void;
}

export const TerminalOutput: React.FC<TerminalOutputProps> = ({
  content = '',
  lines,
  title,
  variant = 'code',
  showCopy = false,
  onCopy,
}) => {
  const textClass =
    variant === 'error'
      ? 'text-red-400'
      : variant === 'logs'
        ? 'text-gray-200'
        : 'text-gray-200';

  const handleCopy = async () => {
    try {
      const textToCopy = lines ? lines.map((l) => l.text).join('\n') : content;
      await navigator.clipboard.writeText(textToCopy);
      onCopy?.();
    } catch {
      // Clipboard may fail in non-secure contexts; callers can handle UI feedback via onCopy.
    }
  };

  return (
    <div className="bg-gray-900 rounded-lg border border-gray-700 overflow-hidden">
      {(title || showCopy) && (
        <div className="flex items-center justify-between px-4 py-3 border-b border-gray-800">
          <div className="text-sm font-medium text-gray-200">{title}</div>
          {showCopy && (
            <button
              onClick={handleCopy}
              className="px-3 py-1 text-xs font-medium text-gray-200 bg-gray-800 hover:bg-gray-700 rounded-md transition-colors"
              title="Copy to clipboard"
              type="button"
            >
              Copy
            </button>
          )}
        </div>
      )}
      <div
        className={`p-4 font-mono text-sm overflow-auto ${textClass}`}
        style={{
          maxHeight: '600px',
          minHeight: '400px',
          whiteSpace: 'pre-wrap',
          wordBreak: 'break-word',
        }}
      >
        {lines
          ? lines.map((line, index) => (
              <div key={index} className={line.className}>
                {line.text || ' '}
              </div>
            ))
          : (content || ' ')}
      </div>
    </div>
  );
};
