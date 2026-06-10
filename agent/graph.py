import ast

from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import END, StateGraph

from agent.config_parser import AgentConfig, LLMConfigValidator
from agent.enums import AgentScenario, CodeValidationDecision
from agent.llm.factory import create_llm_from_config
from agent.observability.logging import log_code_validation_error, log_llm_call
from agent.observability.tracking import track_node_execution
from agent.prompts.strategy_coding import (
    CODE_VALIDATION_ERROR_TEMPLATE,
    SCENARIO_INSTRUCTION_EXISTING_STRATEGY,
    SCENARIO_INSTRUCTION_NEW_STRATEGY,
    SYSTEM_PROMPT_TEMPLATE,
    USER_PROMPT_TEMPLATE,
)
from agent.state import AgentRunState
from agent.utils.codebase import _escape_code_for_template, load_codebase_context
from agent.utils.formatting import format_metrics
from agent.utils.validation import (
    find_base_strategy_class,
    validate_strategy_class,
    validate_syntax,
)
from shared.types.data import AgentStatus

config = AgentConfig()


# Keeping preprocessing nodes as part of the graph for observability
@track_node_execution("validate_context")
def validate_context_node(state: AgentRunState) -> AgentRunState:  # noqa: C901
    """Validate that the context combination is valid for the explicit scenario.

    Args:
    ----
        state: AgentRunState with scenario and context fields

    Returns:
    -------
        AgentRunState with status="failed" and error_message if validation fails,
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

    if scenario == AgentScenario.NEW_STRATEGY:
        # First run must have instructions or investment committee guidance
        if run_number == 1 and not (has_investment_committee or has_instructions):
            errors.append(
                "New strategy scenario requires either "
                + "investment_committee_instructions or "
                + "user_instructions on first run"
            )

        # First run cannot have code
        if run_number == 1 and has_code:
            errors.append("New strategy scenario cannot have code on first run")

        # Subsequent runs must have user instructions
        if run_number > 1 and not has_instructions:
            errors.append(
                "New strategy scenario requires user_instructions on runs > 1"
            )

    elif scenario == AgentScenario.EXISTING_STRATEGY:
        # Existing strategy scenario must always have code
        if not has_code:
            errors.append("Existing strategy scenario requires code")
        # Existing strategy scenario must have either stacktrace or metrics but not both
        if has_stacktrace and has_metrics:
            errors.append(
                "Existing strategy scenario cannot have both stacktrace and metrics"
            )
        if not has_stacktrace and not has_metrics:
            errors.append(
                "Existing strategy scenario requires either stacktrace or metrics"
            )
        # Subsequent runs must have user instructions
        if run_number > 1 and not has_instructions:
            errors.append(
                "Existing strategy scenario requires user_instructions on runs > 1"
            )
    else:
        errors.append("Invalid scenario")

    if errors:
        state["status"] = AgentStatus.FAILED.value
        state["error_message"] = "; ".join(errors)
        return state

    return state


# Keeping preprocessing nodes as part of the graph for observability
@track_node_execution("assemble_context")
def assemble_context_node(state: AgentRunState) -> AgentRunState:
    """Assemble all context into a formatted prompt.

    Args:
    ----
        state: AgentRunState with context fields

    Returns:
    -------
        AgentRunState with assembled_context field populated

    """
    context_parts = []

    # Investment Committee guidance
    if state.get("investment_committee_instructions"):
        context_parts.append(
            "## Investment Committee "
            f"Guidance\n{state['investment_committee_instructions']}"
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
        escaped_code = _escape_code_for_template(state["code"])
        context_parts.append(
            f"## Current Strategy Code\n```python\n{escaped_code}\n```"
        )

    # Stacktrace
    if state.get("stack_trace"):
        context_parts.append(f"## Error Stacktrace\n```\n{state['stack_trace']}\n```")
        if state.get("run_number", 1) > 1:
            context_parts.append(
                "**Note**: This stacktrace is from a previous version of the code, "
                "before the agent's modifications. "
                "Use it as reference for what to avoid."
            )

    # Metrics
    if state.get("metrics"):
        metrics_str = format_metrics(state["metrics"])
        context_parts.append(f"## Trial Metrics\n{metrics_str}")

    state["assembled_context"] = "\n\n".join(context_parts)
    return state


@track_node_execution("generate_code")
def generate_code_node(state: AgentRunState) -> AgentRunState:
    """Generate or modify strategy code.

    Args:
    ----
        state: AgentRunState with assembled_context and scenario

    Returns:
    -------
        AgentRunState with generated_code populated

    """
    # Get LLM config from state
    llm_config_dict = state.get("llm_config")
    if not llm_config_dict:
        raise ValueError("llm_config is required in state for agent run")

    # Validate and create LLMConfig
    llm_config = LLMConfigValidator.validate(llm_config_dict)

    # Create LLM instance
    llm = create_llm_from_config(llm_config, llm_config.responses)

    # Load codebase context (actual code files)
    codebase_context = load_codebase_context()

    # Use explicit scenario from state
    scenario = state.get("scenario", AgentScenario.NEW_STRATEGY)

    # Get scenario-specific instruction from prompts
    if scenario == AgentScenario.NEW_STRATEGY:
        scenario_instruction = SCENARIO_INSTRUCTION_NEW_STRATEGY
    elif scenario == AgentScenario.EXISTING_STRATEGY:
        scenario_instruction = SCENARIO_INSTRUCTION_EXISTING_STRATEGY

    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
        scenario_instruction=scenario_instruction
    )
    user_prompt = USER_PROMPT_TEMPLATE.format(
        codebase_context=codebase_context, context=state["assembled_context"]
    )

    prompt = ChatPromptTemplate.from_messages(
        [("system", system_prompt), ("human", user_prompt)]
    )

    # Generate code
    response = llm.invoke(prompt)
    generated_code = response.content.strip()

    # Extract LLM call metadata from response
    llm_call_data = getattr(response, "_llm_call_metadata", {})
    llm_call_data["generated_code"] = generated_code

    # Store LLM call data in state
    state["llm_calls"].append(llm_call_data)

    # Structured logging
    log_llm_call(llm_call_data, state.get("session_id"), state.get("run_number"))

    # Remove markdown code blocks if present
    if generated_code.startswith("```python"):
        generated_code = generated_code[9:]
    if generated_code.startswith("```"):
        generated_code = generated_code[3:]
    if generated_code.endswith("```"):
        generated_code = generated_code[:-3]
    generated_code = generated_code.strip()

    state["generated_code"] = generated_code
    state["code_validation_errors"] = []

    return state


@track_node_execution("validate_code")
def validate_code_node(state: AgentRunState) -> AgentRunState:
    """Validate the generated code.

    Args:
    ----
        state: AgentRunState with generated_code

    Returns:
    -------
        AgentRunState with code_validation_errors and code_validation_attempts updated,
        and final_code/status set if validation passes

    """
    code = state["generated_code"]
    errors = []

    # 1. Python syntax validation
    syntax_errors = validate_syntax(code)
    errors.extend(syntax_errors)
    if syntax_errors:
        state["code_validation_errors"] = errors
        state["code_validation_attempts"] = state.get("code_validation_attempts") + 1
        return state

    # 2. Strategy structure validation (AST-based)
    try:
        tree = ast.parse(code)
        strategy_class = find_base_strategy_class(tree)

        if not strategy_class:
            errors.append("Code must define a class that inherits from BaseStrategy")
        else:
            structure_errors = validate_strategy_class(strategy_class)
            errors.extend(structure_errors)

    except Exception as e:
        errors.append(f"Structure validation error: {str(e)}")

    state["code_validation_errors"] = errors
    state["code_validation_attempts"] = state.get("code_validation_attempts") + 1

    if errors:
        return state

    # Validation passed
    state["final_code"] = code
    state["status"] = AgentStatus.SUCCESS.value
    return state


def is_context_valid(state: AgentRunState) -> str:
    """Route after context validation: stop the run if validation failed.

    Args:
    ----
        state: AgentRunState after validate_context_node

    Returns:
    -------
        str: "failed" if context validation failed, "valid" otherwise

    """
    if state.get("status") == AgentStatus.FAILED.value:
        return "failed"
    return "valid"


def should_retry_code_validation(state: AgentRunState) -> str:
    """Determine if code validation should be retried.

    Args:
    ----
        state: AgentRunState with code_validation_errors and code_validation_attempts

    Returns:
    -------
        str: One of CodeValidationDecision enum values

    """
    max_attempts = config.max_code_validation_attempts

    if state["code_validation_errors"]:
        log_code_validation_error(
            {
                "code_validation_errors": state["code_validation_errors"],
                "code_validation_attempts": state["code_validation_attempts"],
                "max_attempts": max_attempts,
            },
            state.get("session_id"),
            state.get("run_number"),
        )
        if state["code_validation_attempts"] < max_attempts:
            return CodeValidationDecision.RETRY
        else:
            return CodeValidationDecision.MAX_ATTEMPTS
    else:
        return CodeValidationDecision.SUCCESS


@track_node_execution("handle_code_validation_failure")
def handle_code_validation_failure_node(state: AgentRunState) -> AgentRunState:
    """Handle code validation failures by updating context with errors.

    Args:
    ----
        state: AgentRunState with code_validation_errors and code_validation_attempts

    Returns:
    -------
        AgentRunState with assembled_context updated with error information

    """
    errors = state["code_validation_errors"]
    attempts = state["code_validation_attempts"]

    errors_list = "\n".join(f"- {error}" for error in errors)
    error_context = CODE_VALIDATION_ERROR_TEMPLATE.format(
        attempts=attempts, errors_list=errors_list
    )

    state["assembled_context"] += "\n\n" + error_context

    return state


@track_node_execution("handle_max_attempts")
def handle_max_attempts_node(state: AgentRunState) -> AgentRunState:
    """Handle case when maximum code validation attempts have been reached.

    Args:
    ----
        state: AgentRunState with code_validation_errors and code_validation_attempts

    Returns:
    -------
        AgentRunState with status set to FAILED, error_message populated,
        and final_code set to the last generated code (for debugging)

    """
    errors = state["code_validation_errors"]
    attempts = state["code_validation_attempts"]
    max_attempts = config.max_code_validation_attempts

    errors_list = "; ".join(errors)
    error_message = (
        f"Failed to generate valid code after {attempts} attempts "
        f"(max: {max_attempts}). Validation errors: {errors_list}"
    )

    state["status"] = AgentStatus.FAILED.value
    state["error_message"] = error_message
    # Return the last generated code for debugging purposes
    state["final_code"] = state.get("generated_code")

    return state


def create_agent_graph():
    """Create the LangGraph workflow for the reasoning agent.

    Returns
    -------
        Compiled LangGraph workflow

    """
    workflow = StateGraph(AgentRunState)

    # Add nodes
    workflow.add_node("validate_context", validate_context_node)
    workflow.add_node("assemble_context", assemble_context_node)
    workflow.add_node("generate_code", generate_code_node)
    workflow.add_node("validate_code", validate_code_node)
    workflow.add_node(
        "handle_code_validation_failure", handle_code_validation_failure_node
    )
    workflow.add_node("handle_max_attempts", handle_max_attempts_node)

    # Define edges
    workflow.set_entry_point("validate_context")

    # Stop immediately if the context combination is invalid,
    # before any LLM call is made.
    workflow.add_conditional_edges(
        "validate_context",
        is_context_valid,
        {
            "valid": "assemble_context",
            "failed": END,
        },
    )
    workflow.add_edge("assemble_context", "generate_code")
    workflow.add_edge("generate_code", "validate_code")

    # Conditional edge from code validation
    workflow.add_conditional_edges(
        "validate_code",
        should_retry_code_validation,
        {
            CodeValidationDecision.RETRY: "handle_code_validation_failure",
            CodeValidationDecision.SUCCESS: END,
            CodeValidationDecision.MAX_ATTEMPTS: "handle_max_attempts",
        },
    )

    # After handling max attempts, end the graph
    workflow.add_edge("handle_max_attempts", END)

    workflow.add_edge("handle_code_validation_failure", "generate_code")

    return workflow.compile()
