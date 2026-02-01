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
  /** When true, render an editable textarea with the same terminal styling. Requires value + onChange. */
  editable?: boolean;
  value?: string;
  onChange?: (value: string) => void;
}

export const TerminalOutput: React.FC<TerminalOutputProps> = ({
  content = '',
  lines,
  title,
  variant = 'code',
  showCopy = false,
  onCopy,
  editable = false,
  value,
  onChange,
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

  const innerStyle = {
    maxHeight: '600px',
    minHeight: '400px',
    whiteSpace: 'pre-wrap' as const,
    wordBreak: 'break-word' as const,
  };

  return (
    <div className="bg-base rounded-lg border border-secondary overflow-hidden">
      {(title || showCopy) && !editable && (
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
      {editable ? (
        <>
          <div className="px-4 py-3 border-b border-secondary bg-gray-800">
            <span className="text-sm font-bold text-gray-200">Editable</span>
          </div>
          <textarea
            value={value ?? ''}
            onChange={(e) => onChange?.(e.target.value)}
            className={`block w-full p-4 font-mono text-sm overflow-auto resize-y bg-transparent border-0 focus:outline-none focus:ring-0 ${textClass}`}
            style={innerStyle}
            aria-label="Experiment config (JSON)"
            spellCheck={false}
          />
        </>
      ) : (
        <div
          className={`p-4 font-mono text-sm overflow-auto ${textClass}`}
          style={innerStyle}
        >
          {lines
            ? lines.map((line, index) => (
                <div key={index} className={line.className}>
                  {line.text || ' '}
                </div>
              ))
            : (content || ' ')}
        </div>
      )}
    </div>
  );
};
