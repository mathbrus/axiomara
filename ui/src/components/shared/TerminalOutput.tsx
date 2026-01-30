'use client';

import React from 'react';
import { Button } from '@/components/ui/Button';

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
    <div className="bg-base rounded-lg border border-secondary overflow-hidden">
      {(title || showCopy) && (
        <div className="flex items-center justify-between px-4 py-3 border-b border-secondary">
          <div className="text-sm font-medium text-gray-200">{title}</div>
          {showCopy && (
            <Button
              onClick={handleCopy}
              variant="ghost"
              className="px-3 py-1 text-xs text-gray-200 hover:text-white"
              title="Copy to clipboard"
            >
              Copy
            </Button>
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
