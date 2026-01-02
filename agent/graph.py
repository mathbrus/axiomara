"""LangGraph workflow for the reasoning agent.

This module defines the LangGraph workflow that orchestrates the agent's
code generation and validation process.
"""

import ast
import importlib
import sys
from pathlib import Path
from typing import Dict, Any

from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

from agent.config_parser import AgentConfig
from agent.state import AgentState
from agent.observability import track_node_execution, ObservableChatOpenAI
from agent.prompts.strategy_generation import (
    STRATEGY_GENERATION_SYSTEM,
    STRATEGY_GENERATION_HUMAN,
    SCENARIO_INSTRUCTION_NEW_STRATEGY,
    SCENARIO_INSTRUCTION_EXISTING_STRATEGY,
)

CODEBASE_DIR = Path("/app/codebase")
config = AgentConfig()


def format_metrics(metrics: Dict[str, Any]) -> str:
    """Format metrics dictionary into a readable string.

    Args:
    ----
        metrics: Dictionary containing performance and operations metrics

    Returns:
    -------
        Formatted string representation of metrics

    """
    formatted_parts = []

    if "performance" in metrics:
        formatted_parts.append("### Performance Metrics")
        for perf in metrics["performance"]:
            formatted_parts.append(f"- ROI: {perf.get('roi', 'N/A')}")
            formatted_parts.append(f"- Net Profit: {perf.get('net_profit', 'N/A')}")
            formatted_parts.append(
                f"- Portfolio Value: {perf.get('portfolio_value', 'N/A')}"
            )

    if "operations" in metrics:
        formatted_parts.append("### Operations Metrics")
        for ops in metrics["operations"]:
            formatted_parts.append(
                f"- Total Filled Orders: {ops.get('total_filled_orders', 'N/A')}"
            )
            formatted_parts.append(
                f"- Total Fees Paid: {ops.get('total_fees_paid', 'N/A')}"
            )

    return "\n".join(formatted_parts) if formatted_parts else str(metrics)


def load_codebase_context() -> str:
    """Load relevant codebase files to include in LLM context.

    Returns
    -------
        Formatted string containing codebase context with code blocks

    """
    context_parts = []

    # Base strategy and parameters
    strategy_file = CODEBASE_DIR / "deepalpharesearch" / "strategy" / "strategy.py"
    if strategy_file.exists():
        context_parts.append(
            f"## BaseStrategy and BaseStrategyParameters\n```python\n{strategy_file.read_text()}\n```"
        )

    # Trading modules
    order_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "order.py"
    if order_file.exists():
        context_parts.append(
            f"## Order Classes\n```python\n{order_file.read_text()}\n```"
        )

    signal_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "signal.py"
    if signal_file.exists():
        context_parts.append(
            f"## Signal Class\n```python\n{signal_file.read_text()}\n```"
        )

    enums_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "enums.py"
    if enums_file.exists():
        context_parts.append(
            f"## Trading Enums\n```python\n{enums_file.read_text()}\n```"
        )

    # Market data interface
    market_data_file = CODEBASE_DIR / "deepalpharesearch" / "data" / "market_data.py"
    if market_data_file.exists():
        context_parts.append(
            f"## MultiLevelMarketData Interface\n```python\n{market_data_file.read_text()}\n```"
        )

    # Example strategy implementations
    examples_dir = (
        CODEBASE_DIR / "deepalpharesearch" / "strategy" / "example_implementations"
    )
    # Include at least one example strategy (prefer simple_trend_strategy)
    simple_trend = examples_dir / "simple_trend_strategy" / "implementation.py"
    if simple_trend.exists():
        context_parts.append(
            f"## Example Strategy: SimpleTrendStrategy\n```python\n{simple_trend.read_text()}\n```"
        )

    return "\n\n".join(context_parts)


@track_node_execution("validate_context")
def validate_context_node(state: AgentState) -> AgentState:
    """Validate that the context combination is valid for the explicit scenario.

    Args:
    ----
        state: AgentState with scenario and context fields

    Returns:
    -------
        AgentState with status="failed" and error_message if validation fails,
        otherwise unchanged state

    """
    scenario = state.get("scenario")
    has_code = state.get("code") is not None
    has_instructions = state.get("user_instructions") is not None
    has_investment_committee = (
        state.get("investment_committee_instructions") is not None
    )
    has_stacktrace = state.get("stack_trace") is not None
    has_metrics = state.get("metrics") is not None
    run_number = state.get("run_number", 1)

    errors = []

    if scenario == "new_strategy":
        # New Strategy Scenario validations
        if run_number == 1:
            # First run must have instructions or investment committee guidance
            if not (has_investment_committee or has_instructions):
                errors.append(
                    "New strategy scenario requires either investment_committee_instructions "
                    "or user_instructions on first run"
                )

            # First run cannot have code
            if has_code:
                errors.append("New strategy scenario cannot have code on first run")
        if run_number > 1:
            # Subsequent runs must have user instructions
            if not has_instructions:
                errors.append(
                    "New strategy scenario requires user_instructions on runs > 1"
                )

    elif scenario == "existing_strategy":
        # Existing Strategy Scenario validations
        if run_number > 1:
            # Subsequent runs must have user instructions
            if not has_instructions:
                errors.append(
                    "Existing strategy scenario requires user_instructions on runs > 1"
                )

    if errors:
        state["status"] = "failed"
        state["error_message"] = "; ".join(errors)
        return state

    return state


@track_node_execution("assemble_context")
def assemble_context_node(state: AgentState) -> AgentState:
    """Assemble all context into a formatted prompt.

    Args:
    ----
        state: AgentState with context fields

    Returns:
    -------
        AgentState with assembled_context field populated

    """
    context_parts = []

    # Investment Committee guidance
    if state.get("investment_committee_instructions"):
        context_parts.append(
            f"## Investment Committee Guidance\n{state['investment_committee_instructions']}"
        )

    # User instructions
    if state.get("user_instructions"):
        context_parts.append(f"## User Instructions\n{state['user_instructions']}")

    # Previous instructions (for context) - from persistent session
    if state.get("previous_user_instructions"):
        context_parts.append(
            "## Previous User Instructions\n"
            + "\n".join(f"- {inst}" for inst in state["previous_user_instructions"])
        )

    # Existing code
    if state.get("code"):
        context_parts.append(
            f"## Current Strategy Code\n```python\n{state['code']}\n```"
        )

    # Stacktrace
    if state.get("stack_trace"):
        context_parts.append(f"## Error Stacktrace\n```\n{state['stack_trace']}\n```")
        if state.get("run_number", 1) > 1:
            context_parts.append(
                "**Note**: This stacktrace is from a previous version of the code, "
                "before the agent's modifications. Use it as reference for what to avoid."
            )

    # Metrics
    if state.get("metrics"):
        metrics_str = format_metrics(state["metrics"])
        context_parts.append(f"## Trial Metrics\n{metrics_str}")

    state["assembled_context"] = "\n\n".join(context_parts)
    return state


@track_node_execution("generate_code")
def generate_code_node(state: AgentState) -> AgentState:
    """Generate or modify strategy code using LLM.

    Args:
    ----
        state: AgentState with assembled_context and scenario

    Returns:
    -------
        AgentState with generated_code populated

    """
    llm = ObservableChatOpenAI(
        model=config.llm_model, temperature=config.llm_temperature
    )

    # Load codebase context (actual code files)
    codebase_context = load_codebase_context()

    # Use explicit scenario from state
    scenario = state.get("scenario", "new_strategy")

    # Get scenario-specific instruction from prompts
    if scenario == "new_strategy":
        scenario_instruction = SCENARIO_INSTRUCTION_NEW_STRATEGY
    else:
        scenario_instruction = SCENARIO_INSTRUCTION_EXISTING_STRATEGY

    system_message = STRATEGY_GENERATION_SYSTEM.format(
        scenario_instruction=scenario_instruction
    )
    human_message = STRATEGY_GENERATION_HUMAN.format(
        codebase_context=codebase_context, context=state["assembled_context"]
    )

    prompt = ChatPromptTemplate.from_messages(
        [("system", system_message), ("human", human_message)]
    )

    # Generate code
    response = llm.invoke(prompt)

    # Extract observability data from response
    llm_call_data = getattr(response, "_observability_data", {})
    llm_call_data["call_id"] = f"llm_{len(state.get('llm_calls', [])) + 1:03d}"
    llm_call_data["node_name"] = "generate_code"

    # Store LLM call data in state
    if "llm_calls" not in state:
        state["llm_calls"] = []
    state["llm_calls"].append(llm_call_data)

    # Structured logging
    from agent.observability import log_llm_call

    log_llm_call(llm_call_data, state.get("session_id", "unknown"))

    generated_code = response.content.strip()

    # Remove markdown code blocks if present
    if generated_code.startswith("```python"):
        generated_code = generated_code[9:]
    if generated_code.startswith("```"):
        generated_code = generated_code[3:]
    if generated_code.endswith("```"):
        generated_code = generated_code[:-3]
    generated_code = generated_code.strip()

    state["generated_code"] = generated_code
    state["validation_attempts"] = 0
    state["validation_errors"] = []

    return state


@track_node_execution("validate_code")
def validate_code_node(state: AgentState) -> AgentState:
    """Validate the generated code.

    Args:
    ----
        state: AgentState with generated_code

    Returns:
    -------
        AgentState with validation_errors and validation_attempts updated,
        and final_code/status set if validation passes

    """
    code = state["generated_code"]
    errors = []

    # 1. Python syntax validation
    try:
        ast.parse(code)
    except SyntaxError as e:
        errors.append(f"Syntax error: {str(e)}")
        state["validation_errors"] = errors
        state["validation_attempts"] = state.get("validation_attempts", 0) + 1
        return state

    # 2. Strategy structure validation (AST-based)
    try:
        # Check for required class
        tree = ast.parse(code)
        has_base_strategy = False
        has_generate_signals = False
        has_parameters_model = False
        has_version = False
        has_description = False

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Check inheritance
                for base in node.bases:
                    if isinstance(base, ast.Name) and base.id == "BaseStrategy":
                        has_base_strategy = True

                        # Check for required methods and attributes
                        for item in node.body:
                            if (
                                isinstance(item, ast.FunctionDef)
                                and item.name == "generate_signals"
                            ):
                                has_generate_signals = True
                            if isinstance(item, ast.Assign):
                                for target in item.targets:
                                    if isinstance(target, ast.Name):
                                        if target.id == "version":
                                            has_version = True
                                        if target.id == "description":
                                            has_description = True
                            if isinstance(item, ast.AnnAssign) and isinstance(
                                item.target, ast.Name
                            ):
                                if item.target.id == "parameters_model":
                                    has_parameters_model = True

        if not has_base_strategy:
            errors.append("Code must define a class that inherits from BaseStrategy")
        if not has_generate_signals:
            errors.append("Strategy class must implement generate_signals() method")
        if not has_parameters_model:
            errors.append("Strategy class must define parameters_model class variable")
        if not has_version:
            errors.append("Strategy class must define version attribute")
        if not has_description:
            errors.append("Strategy class must define description attribute")

    except Exception as e:
        errors.append(f"Structure validation error: {str(e)}")

    # 3. Optional: Import validation (using copied codebase)
    # This verifies that imports can resolve using the copied code files
    try:
        # Add codebase to path for import validation
        codebase_path = Path("/app/codebase")
        if codebase_path.exists() and str(codebase_path) not in sys.path:
            sys.path.insert(0, str(codebase_path))

        # Try to import key modules (codebase is available in container)
        critical_imports = [
            "deepalpharesearch.strategy.strategy",
            "deepalpharesearch.trading.order",
            "deepalpharesearch.trading.enums",
        ]
        for imp in critical_imports:
            try:
                importlib.import_module(imp)
            except ImportError:
                # Non-critical: log but don't fail validation
                # This helps catch import issues early but doesn't block generation
                pass

    except Exception:
        # Import validation is optional, don't fail on errors
        pass

    state["validation_errors"] = errors
    state["validation_attempts"] = state.get("validation_attempts", 0) + 1

    if errors:
        return state

    # Validation passed
    state["final_code"] = code
    state["status"] = "completed"
    return state


def should_retry_validation(state: AgentState) -> str:
    """Determine if validation should be retried.

    Args:
    ----
        state: AgentState with validation_errors and validation_attempts

    Returns:
    -------
        str: One of "retry", "success", or "max_attempts"

    """
    max_attempts = config.max_validation_attempts

    if state["validation_errors"]:
        if state["validation_attempts"] < max_attempts:
            return "retry"
        else:
            return "max_attempts"
    else:
        return "success"


@track_node_execution("handle_validation_failure")
def handle_validation_failure_node(state: AgentState) -> AgentState:
    """Handle validation failures by updating context with errors.

    Args:
    ----
        state: AgentState with validation_errors and validation_attempts

    Returns:
    -------
        AgentState with assembled_context updated with error information

    """
    from agent.prompts.strategy_generation import VALIDATION_ERROR_CONTEXT

    errors = state["validation_errors"]
    attempts = state["validation_attempts"]

    # Format validation errors using centralized prompt
    errors_list = "\n".join(f"- {error}" for error in errors)
    error_context = VALIDATION_ERROR_CONTEXT.format(
        attempts=attempts, errors_list=errors_list
    )

    # Append to assembled context
    if state.get("assembled_context"):
        state["assembled_context"] += "\n\n" + error_context
    else:
        state["assembled_context"] = error_context

    return state


def create_agent_graph():
    """Create the LangGraph workflow for the reasoning agent.

    Returns
    -------
        Compiled LangGraph workflow

    """
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("validate_context", validate_context_node)
    workflow.add_node("assemble_context", assemble_context_node)
    workflow.add_node("generate_code", generate_code_node)
    workflow.add_node("validate_code", validate_code_node)
    workflow.add_node("handle_validation_failure", handle_validation_failure_node)

    # Define edges
    workflow.set_entry_point("validate_context")

    workflow.add_edge("validate_context", "assemble_context")
    workflow.add_edge("assemble_context", "generate_code")
    workflow.add_edge("generate_code", "validate_code")

    # Conditional edge from validation
    workflow.add_conditional_edges(
        "validate_code",
        should_retry_validation,
        {"retry": "handle_validation_failure", "success": END, "max_attempts": END},
    )

    workflow.add_edge("handle_validation_failure", "generate_code")

    return workflow.compile()
