'use client';

import React, { useMemo } from 'react';
import { RunMetadataModel } from '@/types/api-types';
import { TerminalOutput } from '@/components/shared/TerminalOutput';

interface RunMetadataTabProps {
  run: RunMetadataModel;
}

export const RunMetadataTab: React.FC<RunMetadataTabProps> = ({ run }) => {
  // Format metadata section
  const metadataSection = useMemo(() => {
    const formatDate = (dateString: string) => {
      try {
        return new Date(dateString).toLocaleString();
      } catch {
        return dateString;
      }
    };

    const formatDuration = (seconds: number): string => {
      if (seconds < 60) {
        return `${seconds.toFixed(1)}s`;
      }
      const minutes = Math.floor(seconds / 60);
      const remainingSeconds = seconds % 60;
      if (minutes < 60) {
        return `${minutes}m ${remainingSeconds.toFixed(0)}s`;
      }
      const hours = Math.floor(minutes / 60);
      const remainingMinutes = minutes % 60;
      return `${hours}h ${remainingMinutes}m ${remainingSeconds.toFixed(0)}s`;
    };

    const lines = [
      'Run Metadata',
      '============',
      '',
      `Run Number: ${run.run_number}`,
      `Started At: ${formatDate(run.started_at)}`,
      `Completed At: ${run.completed_at ? formatDate(run.completed_at) : 'N/A'}`,
      `Duration: ${formatDuration(run.duration_seconds)}`,
      '',
      'Aggregate Metrics:',
      `  Nodes Executed: ${run.aggregate_metrics.nodes_executed}`,
      `  LLM Calls: ${run.aggregate_metrics.llm_calls}`,
      `  Input Tokens: ${run.aggregate_metrics.input_tokens.toLocaleString()}`,
      `  Output Tokens: ${run.aggregate_metrics.output_tokens.toLocaleString()}`,
      `  Total Tokens: ${run.aggregate_metrics.total_tokens.toLocaleString()}`,
      `  Code Validation Attempts: ${run.aggregate_metrics.code_validation_attempts}`,
      '',
      'LLM Configuration:',
      `  Model: ${run.llm_config.model}`,
      `  Temperature: ${run.llm_config.temperature}`,
      '',
    ];

    return lines.join('\n');
  }, [run]);

  // Format prompts section
  const promptsSection = useMemo(() => {
    if (!run.llm_calls || run.llm_calls.length === 0) {
      return 'No LLM calls recorded for this run.';
    }

    const sections: string[] = [];

    run.llm_calls.forEach((llmCall, index) => {
      sections.push(`\n${'='.repeat(80)}`);
      sections.push(`LLM Call #${index + 1}`);
      sections.push(`${'='.repeat(80)}`);

      if (llmCall.model) {
        sections.push(`Model: ${llmCall.model}`);
      }
      if (llmCall.timestamp) {
        sections.push(`Timestamp: ${new Date(llmCall.timestamp).toLocaleString()}`);
      }
      if (llmCall.input_tokens !== undefined) {
        sections.push(`Input Tokens: ${llmCall.input_tokens.toLocaleString()}`);
      }
      if (llmCall.output_tokens !== undefined) {
        sections.push(`Output Tokens: ${llmCall.output_tokens.toLocaleString()}`);
      }
      if (llmCall.total_tokens !== undefined) {
        sections.push(`Total Tokens: ${llmCall.total_tokens.toLocaleString()}`);
      }
      if (llmCall.latency_seconds !== undefined) {
        sections.push(`Latency: ${llmCall.latency_seconds.toFixed(3)}s`);
      }

      sections.push('');

      if (llmCall.system_prompt) {
        sections.push('System Prompt:');
        sections.push('-'.repeat(80));
        sections.push(llmCall.system_prompt);
        sections.push('');
      }

      if (llmCall.user_prompt) {
        sections.push('User Prompt:');
        sections.push('-'.repeat(80));
        sections.push(llmCall.user_prompt);
        sections.push('');
      }

      if (llmCall.generated_code) {
        sections.push('Generated Code:');
        sections.push('-'.repeat(80));
        sections.push(llmCall.generated_code);
        sections.push('');
      }
    });

    return sections.join('\n');
  }, [run.llm_calls]);

  const fullContent = useMemo(() => {
    return `${metadataSection}\n\n${'='.repeat(80)}\n\nPrompts and LLM Calls\n${'='.repeat(80)}\n\n${promptsSection}`;
  }, [metadataSection, promptsSection]);

  return (
    <div className="space-y-6">
      <TerminalOutput
        content={fullContent}
        variant="code"
        title="Run Metadata and Prompts"
        showCopy={true}
      />
    </div>
  );
};
