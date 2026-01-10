"""Models for the agent API endpoints.

This module defines Pydantic models for agent operations including
requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, Literal


class AgentRunRequest(BaseModel):
    """Request model for agent run with explicit scenario validation.

    Attributes
    ----------
        scenario: The scenario type: 'new_strategy' for generating new strategies,
                  'existing_strategy' for modifying existing strategies
        session_id: Session ID for continuing an existing session. If not provided,
                    a new session is created.
        investment_committee_instructions: Investment committee guidance (new strategy scenario only)
        user_instructions: User instructions for strategy generation or modification
        code: Strategy code (required for existing_strategy, optional for new_strategy refinement)
        stack_trace: Python stacktrace from trial failure (existing_strategy scenario)
        metrics: Trial execution metrics (existing_strategy scenario)
        trial_id: Trial ID (required for existing_strategy scenario)
        strategy_name: Strategy name (required for existing_strategy scenario)
    """

    scenario: Literal["new_strategy", "existing_strategy"] = Field(
        ...,
        description="The scenario type: 'new_strategy' for generating new strategies, "
                   "'existing_strategy' for modifying existing strategies"
    )

    session_id: Optional[str] = Field(
        None,
        description="Session ID for continuing an existing session. If not provided, a new session is created."
    )

    investment_committee_instructions: Optional[str] = Field(
        None,
        description="Investment committee guidance (new strategy scenario only)"
    )

    user_instructions: Optional[str] = Field(
        None,
        description="User instructions for strategy generation or modification"
    )

    code: Optional[str] = Field(
        None,
        description="Strategy code (required for existing_strategy, optional for new_strategy refinement)"
    )

    stack_trace: Optional[str] = Field(
        None,
        description="Python stacktrace from trial failure (existing_strategy scenario)"
    )

    metrics: Optional[Dict[str, Any]] = Field(
        None,
        description="Trial execution metrics (existing_strategy scenario)"
    )

    trial_id: Optional[str] = Field(
        None,
        description="Trial ID (required for existing_strategy scenario)"
    )

    strategy_name: Optional[str] = Field(
        None,
        description="Strategy name (required for existing_strategy scenario)"
    )


class AgentRunResponse(BaseModel):
    """Response model for agent run.

    Attributes
    ----------
        session_id: Session ID for the agent run
        run_number: Run number for this session
        code: Generated strategy code. If validation failed, contains the last
              generated code for debugging purposes. None only if generation failed
              before producing any code.
        status: Status of the run (pending, completed, failed)
        error_message: Error message if the run failed
    """

    session_id: str
    run_number: int
    code: Optional[str] = None
    status: str
    error_message: Optional[str] = None

    def _repr_pretty_(self, p, cycle):
        """Custom IPython/Jupyter pretty printer for readable output."""
        if cycle:
            p.text("AgentRunResponse(...)")
            return

        p.text("┌─ Agent Run Response ───────────────────────────────────────┐")
        p.breakable()
        p.text(f"│ Session ID: {self.session_id}")
        p.breakable()
        p.text(f"│ Run Number: {self.run_number}")
        p.breakable()
        
        # Status with color indication (using text)
        status_display = self.status.upper()
        p.text(f"│ Status: {status_display}")
        p.breakable()
        
        # Error message if present
        if self.error_message:
            p.text("├──────────────────────────────────────────────────────────┤")
            p.breakable()
            p.text("│ Error Message:")
            p.breakable()
 
            for line in self.error_message.split('\n'):
                p.text(f"│   {line}")
                p.breakable()
        
        # Generated code if present
        if self.code:
            p.text("├──────────────────────────────────────────────────────────┤")
            p.breakable()
            p.text("│ Generated Code:")
            p.breakable()
            
            for line in self.code.split('\n'):
                # Indent code lines
                p.text(f"│   {line}")
                p.breakable()
        
        p.text("└──────────────────────────────────────────────────────────┘")

class AgentAcceptRequest(BaseModel):
    """Request model for accepting agent result.

    Attributes
    ----------
        session_id: Session ID of the agent run to accept
    """

    session_id: str = Field(..., description="Session ID of the agent run to accept")


class AgentAcceptResponse(BaseModel):
    """Response model for accepting agent result.

    Attributes
    ----------
        status: Status of the acceptance
        strategy_name: Name of the inserted strategy
        strategy_version: Version of the inserted strategy
    """

    status: str
    strategy_name: str
    strategy_version: str


class AgentObservabilityResponse(BaseModel):
    """Response model for agent observability data.

    Attributes
    ----------
        session_id: Session ID
        observability: Dictionary mapping run_number to observability data
    """

    session_id: str
    observability: Dict[int, Dict[str, Any]]

    def _repr_pretty_(self, p, cycle):
        """Custom IPython/Jupyter pretty printer for readable output."""
        if cycle:
            p.text("AgentObservabilityResponse(...)")
            return

        p.text("┌─ Agent Observability ──────────────────────────────────────┐")
        p.breakable()
        p.text(f"│ Session ID: {self.session_id:<47}")
        p.breakable()
        
        if not self.observability:
            p.text("│ No observability data available")
        else:
            p.text(f"│ Total Runs: {len(self.observability):<45}")
            p.breakable()
            p.text("├──────────────────────────────────────────────────────────┤")
            p.breakable()
            
            # Sort runs by run_number
            sorted_runs = sorted(self.observability.items())
            
            for run_num, data in sorted_runs:
                p.text(f"│ Run #{run_num}")
                p.breakable()
                
                # Duration
                duration = data.get("duration_seconds")
                if duration:
                    p.text(f"│   Duration: {duration:.2f}s")
                else:
                    p.text("│   Duration: N/A")
                p.breakable()
                
                # Aggregate metrics
                metrics = data.get("aggregate_metrics", {})
                if metrics:
                    p.text("│   Metrics:")
                    p.breakable()
                    
                    llm_calls = metrics.get("total_llm_calls", 0)
                    total_tokens = metrics.get("total_tokens", 0)
                    input_tokens = metrics.get("total_input_tokens", 0)
                    output_tokens = metrics.get("total_output_tokens", 0)
                    llm_latency = metrics.get("total_llm_latency_seconds", 0)
                    nodes_executed = metrics.get("nodes_executed", 0)
                    validation_attempts = metrics.get("validation_attempts", 0)
                    
                    p.text(f"│     • LLM Calls: {llm_calls}")
                    p.breakable()
                    p.text(f"│     • Total Tokens: {total_tokens:,} (in: {input_tokens:,}, out: {output_tokens:,})")
                    p.breakable()
                    if llm_latency:
                        p.text(f"│     • LLM Latency: {llm_latency:.2f}s")
                        p.breakable()
                    p.text(f"│     • Nodes Executed: {nodes_executed}")
                    p.breakable()
                    if validation_attempts:
                        p.text(f"│     • Validation Attempts: {validation_attempts}")
                        p.breakable()
                
                # Node executions summary
                node_executions = data.get("node_executions", [])
                if node_executions:
                    p.text(f"│   Node Executions: {len(node_executions)}")
                    p.breakable()
                
                # LLM calls detail
                llm_calls_list = data.get("llm_calls", [])
                if llm_calls_list:
                    p.text(f"│   LLM Calls Detail: {len(llm_calls_list)} calls")
                    p.breakable()
                    for idx, call in enumerate(llm_calls_list, 1):
                        call_id = call.get("call_id", f"call_{idx}")
                        generated_code = call.get("generated_code", "")
                        input_tokens = call.get("input_tokens", 0)
                        output_tokens = call.get("output_tokens", 0)
                        total_tokens = call.get("total_tokens", 0)
                        
                        p.text(f"│     Call #{idx} ({call_id}):")
                        p.breakable()
                        p.text(f"│       Tokens: {input_tokens:,} in / {output_tokens:,} out (total: {total_tokens:,})")
                        p.breakable()
                        if generated_code:
                            
                            p.text("│       Generated Code:")
                            p.breakable()
                            for line in generated_code.split('\n'):
                                # Indent code lines
                                p.text(f"│         {line}")
                                p.breakable()
                        else:
                            p.text("│       Generated Code: (empty)")
                            p.breakable()
                        
                        # Add separator between calls (except last)
                        if idx < len(llm_calls_list):
                            p.text("│")
                            p.breakable()
                
                # Add separator between runs (except last)
                if run_num != sorted_runs[-1][0]:
                    p.text("├──────────────────────────────────────────────────────────┤")
                    p.breakable()
        
        p.text("└──────────────────────────────────────────────────────────┘")

