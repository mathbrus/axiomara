'use client';

import React, { useMemo } from 'react';
import { RunMetadataModel } from '@/types/api-types';
import { TerminalOutput } from '@/components/shared/TerminalOutput';

interface RunFinalStrategyTabProps {
  run: RunMetadataModel;
}

export const RunFinalStrategyTab: React.FC<RunFinalStrategyTabProps> = ({ run }) => {
  const finalCode = useMemo(() => {
    if (!run.llm_calls || run.llm_calls.length === 0) {
      return null;
    }

    // Find the last generated_code from llm_calls
    for (let i = run.llm_calls.length - 1; i >= 0; i--) {
      const llmCall = run.llm_calls[i];
      if (llmCall.generated_code) {
        return llmCall.generated_code;
      }
    }

    return null;
  }, [run.llm_calls]);

  if (!finalCode) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <p className="text-text-muted mb-2">No code was generated for this run.</p>
        </div>
      </div>
    );
  }

  return (
    <TerminalOutput
      content={finalCode}
      variant="code"
      showCopy={true}
      title="Final Strategy Code"
    />
  );
};
