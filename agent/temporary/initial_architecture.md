# Reasoning Agent Architecture

## Table of Contents

1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Agent Execution Model](#agent-execution-model)
4. [Usage Scenarios](#usage-scenarios)
5. [Context Types and Combinations](#context-types-and-combinations)
6. [Investment Committee](#investment-committee)
7. [Trading Engine Code Access](#trading-engine-code-access)
8. [Prompts Configuration](#prompts-configuration)
9. [Implementation with LangGraph](#implementation-with-langgraph)
10. [Configuration](#configuration)
11. [API Design](#api-design)
12. [Code Examples](#code-examples)
13. [Investment Committee Implementation](#investment-committee-implementation-for-illustration-purposes-only-will-be-implemented-later)
14. [Error Handling and Edge Cases](#error-handling-and-edge-cases)
15. [Future Enhancements](#future-enhancements)
16. [Deployment Considerations](#deployment-considerations)
17. [Observability](#observability)

---

## Overview

The PolyStrat Reasoning Agent is an AI-powered service that generates and adapts trading strategies on demand. It operates as a discrete microservice within the DeepAlphaResearch.ai architecture, using LangGraph and LangChain for orchestration.

### Key Capabilities

- **Generate new strategies**
- **Adapt existing strategies** based on trial results (errors or metrics)
- **Iterative refinement** through multiple runs until user acceptance
- **Formal validation** ensuring all generated strategies are syntactically and structurally valid
- **Version management** with automatic versioning upon acceptance

### Core Requirements

All generated strategies must:
- Be **formally valid** (valid Python syntax, proper class structure)
- Be **versioned** (automatically assigned version numbers)
- Be **insertable** via the existing `POST /api/strategies/` endpoint

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────┐
│         Client (UI/API Consumer)            │
└──────────────┬──────────────────────────────┘
               │
               │ HTTP/REST
               │
┌──────────────▼──────────────────────────────┐
│         Backend API (Main FastAPI)          │
│  ┌──────────────────────────────────────┐  │
│  │  - POST /api/agent/run               │  │
│  │  - POST /api/agent/accept            │  │
│  │  - Session Management                │  │
│  │  - Strategy Insertion                │  │
│  └──────────┬───────────────────────────┘  │
│             │                                │
│             │ Internal HTTP/REST              │
│             │                                 │
┌─────────────▼─────────────────────────────────┐
│      Reasoning Agent Service                 │
│  ┌─────────────────────────────────────────┐ │
│  │   FastAPI Server (Internal API)        │ │
│  │  - POST /internal/process              │ │
│  └──────────┬──────────────────────────────┘ │
│             │                                 │
│  ┌──────────▼──────────────────────────────┐ │
│  │   LangGraph Orchestration              │ │
│  │   - State Management                   │ │
│  │   - Node Execution                     │ │
│  │   - Conditional Routing                │ │
│  └──────────┬──────────────────────────────┘ │
│             │                                 │
│  ┌──────────▼──────────────────────────────┐ │
│  │   LangChain Components                 │ │
│  │   - LLM Integration                    │ │
│  │   - Prompt Templates                   │ │
│  │   - Code Generation                    │ │
│  │   - Validation Tools                   │ │
│  └────────────────────────────────────────┘ │
└──────────────────────────────────────────────┘
```

### Service Design Principles

- **Thin Agent Service**: The agent service is a thin processing layer that exposes only an internal API. It processes input and returns code, with no session management or client-facing endpoints.
- **Backend as API Gateway**: The backend API (main FastAPI) handles all client requests, session management, and orchestrates calls to the agent service.
- **State Separation**:
  - **Backend** manages persistent session state (single source of truth)
  - **LangGraph** manages ephemeral processing state (exists only during a single run)
- **Synchronous Request/Response**: Each run is a synchronous HTTP call for debuggability and simplicity.
- **Flexible Payload**: JSON easily carries code, instructions, metrics, stacktraces, and other context.
- **Internal Communication**: The backend communicates with the agent service via internal HTTP/REST calls (not pubsub, as it requires 2-way communication).
- **Trading Engine Code Access**: The agent service has access to minimal interface definitions from the trading engine (see [Trading Engine Code Access](#trading-engine-code-access) section for details).

---


## Agent Execution Model

### Runs

The agent operates in discrete **runs**:

- There is always **at least one run**
- Each run produces an **output strategy (code)**
- Runs can be repeated indefinitely until the user accepts the output
- Runs themselves can be a loop of LLM calls until acceptance criteria are met

### Run Flow

```
User Request
    │
    ▼
┌─────────────────┐
│  Agent Run      │
│  (LangGraph)    │
└────────┬────────┘
         │
         ├──► Context Assembly
         │
         ├──► Code Generation/Modification
         │
         ├──► Validation Loop
         │    ├──► Python Syntax Check
         │    ├──► Strategy Structure Check
         │    └──► If Invalid → Retry (max N times)
         │
         └──► Return Code
              │
              ▼
         User Decision
              │
              ├──► Accept → Save Strategy
              │
              └──► Request Another Run → New Instructions → Next Run
```

### State Management Architecture

The system uses a **two-tier state management** approach:

#### Persistent Session State (Backend - Single Source of Truth)

The backend maintains persistent session state that survives across runs:

```python
class AgentSession:
    session_id: str
    run_number: int
    current_code: Optional[str]
    previous_codes: List[str]
    current_user_instructions: Optional[str]
    previous_user_instructions: List[str]
    investment_committee_instructions: Optional[str]
    stack_trace: Optional[str]
    metrics: Optional[Dict[str, Any]]
    status: Literal["pending", "completed", "failed"]
    trial_id: Optional[str]  # For existing strategy scenario
    strategy_name: Optional[str]  # For existing strategy scenario
```

**Characteristics:**
- Stored in backend (database or in-memory store)
- Persists across multiple agent runs
- Single source of truth for session data
- Can be queried independently of agent service

#### Ephemeral Processing State (LangGraph - Per-Run Only)

LangGraph manages temporary state that exists only during a single run execution:

```python
class AgentState(TypedDict):
    """Ephemeral state for processing a single agent run."""
    # ... (defined in Implementation section)
```

**Characteristics:**
- Created from backend session at run start
- Used only during LangGraph execution
- Discarded after run completes
- Contains processing-specific fields (validation attempts, intermediate results)

#### State Flow

```
1. Client sends request to Backend API
   ↓
2. Backend loads/creates persistent AgentSession
   ↓
3. Backend creates ephemeral AgentState from session
   ↓
4. Backend calls Agent Service internal API (/internal/process)
   ↓
5. Agent Service processes AgentState through LangGraph
   ↓
6. Agent Service returns results to Backend
   ↓
7. Backend extracts results → updates persistent AgentSession
   ↓
8. Backend returns response to Client
   ↓
9. Ephemeral AgentState is discarded (in agent service)
```

---

## Usage Scenarios

The agent supports two distinct scenarios, which are **explicitly declared** in the API request via the `scenario` field. This explicit declaration ensures:

- **Clear intent**: The client explicitly states what they want to do
- **Better validation**: Context combinations are validated per scenario
- **Scenario-specific behavior**: Different prompts and logic can be applied
- **Type safety**: Prevents mixing incompatible fields

### 1. New Strategy Scenario

The agent generates a strategy from scratch or incrementally refines one it previously generated.

**Characteristics:**
- Scenario: `"new_strategy"`
- No existing strategy or trial possible
- Can start from investment committee guidance or user instructions only
- Subsequent runs refine previous agent-generated code
- Cannot include stacktrace or metrics (those belong to the existing_strategy scenario)

### 2. Existing Strategy Scenario

The agent modifies an already-existing strategy.

**Characteristics:**
- Scenario: `"existing_strategy"`
- **Must be linked to a trial** (trial_id and strategy_name required)
- Trial results (errors or metrics) guide strategy changes
- Code comes from an existing strategy version
- User can provide additional instructions
- Cannot include investment committee instructions

---

## Context Types and Combinations

### Available Context Types

1. **Investment Committee Guidance** (`investment_committee_instructions`)
   - Free-text guidance containing results from an investment committee round
   - Natural language investment strategy description

2. **Instructions** (`user_instructions`)
   - Free-text guidance provided by the user
   - Can include specific requirements, constraints, or modifications

3. **Code** (`code`)
   - Strategy implementation (Python code)
   - Can be from a previous agent run or an existing strategy

4. **Stacktrace** (`stack_trace`)
   - Python stacktrace resulting from a trial execution
   - Used for error fixing scenarios

5. **Metrics** (`metrics`)
   - Execution metrics produced by a trial
   - Includes performance metrics (ROI, net profit, portfolio value)
   - Includes operations metrics (orders, transfers, fees)

### Valid Context Combinations

**Note**: All combinations are validated based on the explicit `scenario` field in the request. The validation logic ensures that only compatible context combinations are allowed for each scenario.

#### New Strategy Scenario (`scenario: "new_strategy"`)

**Combination 1: Investment Committee And Or User Instructions**
- Run number: 1
- Required: `scenario: "new_strategy"`, `investment_committee_instructions` and or `user_instructions`
- Forbidden: `code`, `stack_trace`, `metrics`, `trial_id`, `strategy_name`

**Combination 2: Code + Instructions** (Refinement)
- Run number: 2 to n
- Required: `scenario: "new_strategy"`, `code` (from previous agent run), `session_id`, `user_instructions`
- Optional: `investment_committee_instructions` (from run 1)
- Forbidden: `stack_trace`, `metrics`, `trial_id`, `strategy_name`

#### Existing Strategy Scenario (`scenario: "existing_strategy"`)

**Combination 5: Code + Stacktrace**
- Run number: 1
- Required: `scenario: "existing_strategy"`, `code`, `stack_trace`, `trial_id`, `strategy_name`
- Optional: `user_instructions`
- Forbidden: `investment_committee_instructions`, `metrics`

**Combination 6: Code + Stacktrace + Instructions**
- Run number: 1 to n
- Required: `scenario: "existing_strategy"`, `code`, `stack_trace`, `trial_id`, `strategy_name`, `session_id` (if not in run 1)
- Optional: `user_instructions`
- **Important**: From run 2 onward, the stacktrace corresponds to a failure from *before* the agent modified the code. The agent must understand this temporal mismatch.
- Forbidden: `investment_committee_instructions`, `metrics`

**Combination 7: Code + Metrics**
- Run number: 1
- Required: `scenario: "existing_strategy"`, `code`, `metrics`, `trial_id`, `strategy_name`
- Optional: `user_instructions`
- Forbidden: `investment_committee_instructions`, `stack_trace`

**Combination 8: Code + Metrics + Instructions**
- Run number: 1 to n
- Required: `scenario: "existing_strategy"`, `code`, `metrics`, `trial_id`, `strategy_name`, `session_id` (if not in run 1)
- Optional: `user_instructions`
- Forbidden: `investment_committee_instructions`, `stack_trace`

---

## Investment Committee

For now this is just for illustration purposes, implementation will come at a later stage.

### Overview

The Investment Committee is a multi-agent system that emulates a human investment committee by having several LLMs take on various roles and converge to an investment strategy in natural language.

### Architecture

```
┌─────────────────────────────────────┐
│   Investment Committee Agent        │
│                                     │
│  ┌─────────┐  ┌─────────┐         │
│  │ Analyst │  │  Risk   │         │
│  │   LLM   │  │ Manager │         │
│  └────┬────┘  │   LLM   │         │
│       │       └────┬────┘         │
│       │            │               │
│       └──────┬─────┘               │
│              │                     │
│       ┌──────▼──────┐             │
│       │  Chairperson │             │
│       │     LLM      │             │
│       └──────┬───────┘             │
│              │                     │
│       ┌──────▼───────┐            │
│       │  Consensus   │            │
│       │   Generator   │            │
│       └──────────────┘            │
└─────────────────────────────────────┘
              │
              ▼
    Investment Strategy (Natural Language)
```

### Roles

1. **Analyst LLM**: Analyzes market conditions and generates investment ideas
2. **Risk Manager LLM**: Evaluates risk and provides risk assessment
3. **Chairperson LLM**: Synthesizes inputs and guides discussion
4. **Consensus Generator**: Produces final investment strategy description

### Future Enhancement

At a later stage, the Investment Committee can be given additional knowledge through an up-to-date source of information (tool to call an external API for market data, news, etc.).

### Integration with Reasoning Agent

The Investment Committee runs **before** the first agent run in the "New Strategy Scenario" when the user requests investment committee guidance. The output becomes `investment_committee_instructions` in the agent context.

---


## Trading Engine Code Access

### Overview

The agent service runs in its own Docker container and needs access to trading engine code for:
1. **LLM Context**: Understanding interface structures, method signatures, and API patterns
2. **Code Validation**: Verifying imports resolve and structure matches requirements
3. **Error Interpretation**: Understanding stacktraces and runtime behavior

### Approach: Code as Documentation

The architecture uses **actual code files as the source of documentation**, ensuring that any code changes are automatically reflected when rebuilding the agent container:

- **Comprehensive Code Copying**: Copy all relevant interface and implementation files at build time
- **Example Strategies**: Include example strategy implementations as reference patterns
- **Dynamic Context Assembly**: Include actual code files in LLM context before each generation
- **AST Validation**: Use abstract syntax tree parsing for structure validation
- **Import Validation**: Verify imports resolve using copied code files

**Key Principle**: Code is the single source of truth. No separate documentation files are maintained.

### Code Files Copied at Build Time

The following comprehensive set of code files are copied into the agent container:

```
agent/
├── Dockerfile
└── codebase/  (copied from trading engine at build time)
    ├── deepalpharesearch/
    │   ├── strategy/
    │   │   ├── strategy.py
    │   │   └── example_implementations/
    │   │       ├── simple_trend_strategy/
    │   │       │   └── implementation.py
    │   │       ├── momentum_strategy/
    │   │       │   └── implementation.py
    │   │       └── mean_reversion_strategy/
    │   │           └── implementation.py
    │   ├── trading/
    │   │   ├── order.py
    │   │   ├── signal.py
    │   │   └── enums.py
    │   └── data/
    │       └── market_data.py
    └── shared/
        └── logging/
            └── logs.py (LogKey)
```

**Rationale:**
- **Complete Interface Definitions**: All classes, methods, and type hints that strategies use
- **Example Implementations**: Real working strategies that demonstrate patterns and best practices
- **Automatic Updates**: Any changes to the codebase are reflected when rebuilding the container
- **Import Validation**: Can verify imports resolve correctly
- **Accurate Context**: LLM sees actual code structure, not potentially outdated documentation

### Code Context Assembly

Before calling the LLM for code generation, the agent dynamically assembles a context that includes:

1. **Base Strategy Code**: The complete `BaseStrategy` and `BaseStrategyParameters` class definitions
2. **Trading Module Code**: Relevant classes from `trading/` (Order, Signal, enums)
3. **Data Module Code**: `MultiLevelMarketData` interface and methods
4. **Example Strategy Code**: One or more complete example strategy implementations
5. **Shared Utilities**: LogKey and other shared constants

This code is included directly in the LLM prompt, ensuring the model has access to:
- Exact method signatures with type hints
- Complete class structures and inheritance
- Real usage patterns from example strategies
- Actual docstrings and comments


---

## Prompts Configuration

### Overview

All prompts are centralized in Python files under the `agent/prompts/` directory. This separation ensures prompts can be modified without touching the logic code.

### File Structure

```
agent/
├── prompts/
│   ├── strategy_generation.py  # Strategy generation prompts
│   └── investment_committee.py  # Investment committee prompts
└── ...
```

### Strategy Generation Prompts (`agent/prompts/strategy_generation.py`)

```python
"""Prompts for strategy code generation."""

# System message template for strategy generation
STRATEGY_GENERATION_SYSTEM = """You are an expert Python developer specializing in algorithmic trading strategies.

{scenario_instruction}

Your task is to generate or modify trading strategies that inherit from BaseStrategy.

Key requirements:
1. The strategy must inherit from BaseStrategy
2. The strategy must define a parameters_model class that inherits from BaseStrategyParameters
3. The strategy must implement the generate_signals() method
4. The strategy must have a version string (e.g., "1.0.0")
5. The strategy must have a description string
6. All code must be valid Python syntax
7. The strategy must use the provided market data API correctly

Study the codebase context provided below to understand:
- Exact class structures and method signatures
- Type hints and parameter requirements
- Usage patterns from example strategies
- Available methods and their return types

Generate complete, runnable Python code. Do not include markdown code blocks, just the raw Python code."""

# Human message template for strategy generation
STRATEGY_GENERATION_HUMAN = """{codebase_context}

---

## Task Context

{context}"""

# Scenario-specific instructions
SCENARIO_INSTRUCTION_NEW_STRATEGY = (
    "You are generating a NEW trading strategy from scratch. "
    "Create a complete, fully functional strategy class. "
    "Use the example strategies in the codebase context as reference for structure and patterns."
)

SCENARIO_INSTRUCTION_EXISTING_STRATEGY = (
    "You are MODIFYING an EXISTING trading strategy. "
    "Analyze the provided code, error/metrics, and make targeted improvements. "
    "Refer to the codebase context to ensure your changes match the expected interfaces."
)

# Validation error context template
VALIDATION_ERROR_CONTEXT = """## Validation Errors (Attempt {attempts})

The previous code generation failed validation with the following errors:
{errors_list}

Please fix these issues in the next code generation."""
```

### Investment Committee Prompts (`agent/prompts/investment_committee.py`)

```python
"""Prompts for investment committee roles."""

ANALYST_PROMPT = """As a senior market analyst, analyze the following market context and generate
investment strategy ideas:

{market_context}

Provide 3-5 concrete investment strategy ideas with rationale."""

RISK_MANAGER_PROMPT = """As a risk management expert, evaluate the following investment ideas for risk:

{analyst_ideas}

Provide risk assessments for each idea, highlighting potential pitfalls and
recommended risk management measures."""

CHAIRPERSON_PROMPT = """As the investment committee chairperson, synthesize the following:

Analyst Ideas:
{analyst_ideas}

Risk Assessments:
{risk_assessments}

Provide a balanced synthesis that incorporates both opportunities and risks."""

CONSENSUS_PROMPT = """Based on the committee discussion:

{chairperson_synthesis}

Generate a final, actionable investment strategy description in natural language.
This will be used to generate Python trading strategy code.
Be specific about:
- Entry conditions
- Exit conditions
- Risk management rules
- Asset selection criteria"""
```

---

## Implementation with LangGraph

### Ephemeral State Definition

**Important**: The `AgentState` below is **ephemeral** - it exists only during a single run execution. The backend maintains the persistent `AgentSession` (see State Management Architecture section).

```python
from typing import TypedDict, List, Optional, Dict, Any, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage

class AgentState(TypedDict):
    """Ephemeral processing state for a single agent run.

    This state is created from the backend's persistent AgentSession at the start
    of each run and discarded after the run completes. It contains:
    - Input context from the persistent session
    - Processing-specific fields (validation attempts, intermediate results)
    - Output results that will be persisted back to the session
    """

    # Scenario
    scenario: Literal["new_strategy", "existing_strategy"]

    # Session information (copied from persistent session)
    session_id: str
    run_number: int

    # Context inputs (from persistent session or request)
    investment_committee_instructions: Optional[str]
    user_instructions: Optional[str]
    code: Optional[str]
    stack_trace: Optional[str]
    metrics: Optional[Dict[str, Any]]
    previous_codes: List[str]  # For context in refinement scenarios
    previous_user_instructions: List[str]  # For context in refinement scenarios

    # Processing state (ephemeral - only exists during this run)
    assembled_context: Optional[str]
    generated_code: Optional[str]
    validation_errors: List[str]
    validation_attempts: int

    # Output (will be persisted back to AgentSession)
    final_code: Optional[str]
    status: Literal["pending", "completed", "failed"]
    error_message: Optional[str]
```

### Graph Structure

```python
from langgraph.graph import StateGraph, END
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

def create_agent_graph():
    """Create the LangGraph workflow for the reasoning agent."""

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
        {
            "retry": "handle_validation_failure",
            "success": END,
            "max_attempts": END
        }
    )

    workflow.add_edge("handle_validation_failure", "generate_code")

    return workflow.compile()
```

### Node Implementations

#### Context Validation Node

```python
def validate_context_node(state: AgentState) -> AgentState:
    """Validate that the context combination is valid for the explicit scenario."""

    scenario = state.get("scenario")
    has_code = state.get("code") is not None
    has_instructions = state.get("user_instructions") is not None
    has_investment_committee = state.get("investment_committee_instructions") is not None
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
                errors.append(
                    "New strategy scenario cannot have code on first run"
                )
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
                    "Existings strategy scenario requires user_instructions on runs > 1"
                )

    if errors:
        state["status"] = "failed"
        state["error_message"] = "; ".join(errors)
        return state

    return state
```

#### Context Assembly Node

```python
def assemble_context_node(state: AgentState) -> AgentState:
    """Assemble all context into a formatted prompt."""

    context_parts = []

    # Investment Committee guidance
    if state.get("investment_committee_instructions"):
        context_parts.append(
            f"## Investment Committee Guidance\n{state['investment_committee_instructions']}"
        )

    # User instructions
    if state.get("user_instructions"):
        context_parts.append(
            f"## User Instructions\n{state['user_instructions']}"
        )

    # Previous instructions (for context) - from persistent session
    if state.get("previous_user_instructions"):
        context_parts.append(
            f"## Previous User Instructions\n" +
            "\n".join(f"- {inst}" for inst in state["previous_user_instructions"])
        )

    # Existing code
    if state.get("code"):
        context_parts.append(
            f"## Current Strategy Code\n```python\n{state['code']}\n```"
        )

    # Stacktrace
    if state.get("stack_trace"):
        context_parts.append(
            f"## Error Stacktrace\n```\n{state['stack_trace']}\n```"
        )
        if state.get("run_number") > 1:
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
```

#### Code Generation Node

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pathlib import Path

# Load codebase files for context
CODEBASE_DIR = Path("/app/codebase")

def load_codebase_context() -> str:
    """Load relevant codebase files to include in LLM context."""

    context_parts = []

    # Base strategy and parameters
    strategy_file = CODEBASE_DIR / "deepalpharesearch" / "strategy" / "strategy.py"
    context_parts.append(f"## BaseStrategy and BaseStrategyParameters\n```python\n{strategy_file.read_text()}\n```")

    # Trading modules
    order_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "order.py"
    context_parts.append(f"## Order Classes\n```python\n{order_file.read_text()}\n```")

    signal_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "signal.py"
    context_parts.append(f"## Signal Class\n```python\n{signal_file.read_text()}\n```")

    enums_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "enums.py"
    context_parts.append(f"## Trading Enums\n```python\n{enums_file.read_text()}\n```")

    # Market data interface
    market_data_file = CODEBASE_DIR / "deepalpharesearch" / "data" / "market_data.py"
    context_parts.append(f"## MultiLevelMarketData Interface\n```python\n{market_data_file.read_text()}\n```")

    # Example strategy implementations
    examples_dir = CODEBASE_DIR / "deepalpharesearch" / "strategy" / "example_implementations"
    # Include at least one example strategy
    simple_trend = examples_dir / "simple_trend_strategy" / "implementation.py"
    context_parts.append(f"## Example Strategy: SimpleTrendStrategy\n```python\n{simple_trend.read_text()}\n```")

    return "\n\n".join(context_parts)

def generate_code_node(state: AgentState) -> AgentState:
    """Generate or modify strategy code using LLM."""

    from agent.config import get_config
    from agent.prompts.strategy_generation import (
        STRATEGY_GENERATION_SYSTEM,
        STRATEGY_GENERATION_HUMAN,
        SCENARIO_INSTRUCTION_NEW_STRATEGY,
        SCENARIO_INSTRUCTION_EXISTING_STRATEGY,
    )

    config = get_config()
    llm = ChatOpenAI(model=config.llm_model, temperature=config.llm_temperature)

    # Load codebase context (actual code files)
    codebase_context = load_codebase_context()

    # Use explicit scenario from state
    scenario = state.get("scenario", "new_strategy")

    # Get scenario-specific instruction from prompts
    if scenario == "new_strategy":
        scenario_instruction = SCENARIO_INSTRUCTION_NEW_STRATEGY
    else:
        scenario_instruction = SCENARIO_INSTRUCTION_EXISTING_STRATEGY

    # Build prompt from centralized prompts
    system_message = STRATEGY_GENERATION_SYSTEM.format(
        scenario_instruction=scenario_instruction
    )
    human_message = STRATEGY_GENERATION_HUMAN.format(
        codebase_context=codebase_context,
        context=state["assembled_context"]
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_message),
        ("human", human_message),
    ])

    # Generate code
    response = llm.invoke(prompt)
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
```

#### Code Validation Node

```python
import ast
import importlib.util
import sys
from io import StringIO

def validate_code_node(state: AgentState) -> AgentState:
    """Validate the generated code."""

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
                            if isinstance(item, ast.FunctionDef) and item.name == "generate_signals":
                                has_generate_signals = True
                            if isinstance(item, ast.Assign):
                                for target in item.targets:
                                    if isinstance(target, ast.Name):
                                        if target.id == "version":
                                            has_version = True
                                        if target.id == "description":
                                            has_description = True
                            if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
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
        import sys
        from pathlib import Path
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
            except ImportError as e:
                # Non-critical: log but don't fail validation
                # This helps catch import issues early but doesn't block generation
                pass

    except Exception as e:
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
    """Determine if validation should be retried."""

    from agent.config import get_config
    config = get_config()
    max_attempts = config.max_validation_attempts

    if state["validation_errors"]:
        if state["validation_attempts"] < max_attempts:
            return "retry"
        else:
            return "max_attempts"
    else:
        return "success"
```

#### Validation Failure Handler Node

```python
def handle_validation_failure_node(state: AgentState) -> AgentState:
    """Handle validation failures by updating context with errors."""

    from agent.prompts.strategy_generation import VALIDATION_ERROR_CONTEXT

    errors = state["validation_errors"]
    attempts = state["validation_attempts"]

    # Format validation errors using centralized prompt
    errors_list = "\n".join(f"- {error}" for error in errors)
    error_context = VALIDATION_ERROR_CONTEXT.format(
        attempts=attempts,
        errors_list=errors_list
    )

    # Append to assembled context
    if state.get("assembled_context"):
        state["assembled_context"] += "\n\n" + error_context
    else:
        state["assembled_context"] = error_context

    return state
```

---

## Configuration

The agent service uses a configuration file.

### Agent Service Configuration

**Config File Location**: `agent/config.yaml`

```yaml
# LLM configuration
llm:
  model: gpt-4
  temperature: 0.1

# Validation configuration
validation:
  # Maximum number of validation retry attempts
  max_attempts: 3
```

**Config Loading** (`agent/config.py`):

```python
"""Configuration loader for agent service."""

import yaml
from pathlib import Path
from typing import Optional

class AgentServiceConfig:
    """Configuration for agent service."""

    def __init__(self):
        """Load configuration from YAML file.

        """
        config_path = Path(__file__).parent / "config.yaml"

        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        llm = config.get("llm")
        self.llm_model = llm.get("model")
        self.llm_temperature = llm.get("temperature")

        validation = config.get("validation", {})
        self.max_validation_attempts = validation.get("max_attempts")

def get_config() -> AgentServiceConfig:
    """Get the agent service configuration instance."""
    config = AgentServiceConfig()
    return config
```

---

## API Design

The API is split into two parts:
1. **Backend API (Main FastAPI)**: Client-facing endpoints for agent operations
2. **Agent Service (Internal API)**: Thin processing layer for code generation

### Backend API (Main FastAPI)

The backend API handles all client requests and session management. It exposes the public endpoints and internally calls the agent service for processing.

Following the existing API structure pattern, the agent endpoints are organized in separate modules:

#### File Structure

```
api/
├── agent/
│   ├── endpoints.py          # Router and endpoint functions
│   ├── requests_models.py   # Request Pydantic models
│   └── response_models.py    # Response Pydantic models
└── main.py                  # Includes agent router
```

#### Request Models (`api/agent/requests_models.py`)

```python
"""Request models for the agent API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to agent operations.
"""

from pydantic import BaseModel, Field, model_validator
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

    @model_validator(mode='after')
    def validate_scenario_fields(self):
        """Validate that required fields are present based on scenario."""
        errors = []

        if self.scenario == "new_strategy":
            if self.code and self.session_id is None:
                errors.append("Code in new_strategy scenario requires session_id (for refinement)")

            if self.stack_trace or self.metrics:
                errors.append(
                    "new_strategy scenario cannot include stack_trace or metrics. "
                    "Use existing_strategy scenario for that."
                )

            if self.trial_id or self.strategy_name:
                errors.append(
                    "new_strategy scenario cannot include trial_id or strategy_name. "
                    "Use existing_strategy scenario for that."
                )

        elif self.scenario == "existing_strategy":
            if not self.code:
                errors.append("existing_strategy scenario requires code")

            if not (self.stack_trace or self.metrics):
                errors.append(
                    "existing_strategy scenario requires either stack_trace or metrics"
                )

            if self.stack_trace and self.metrics:
                errors.append(
                    "existing_strategy scenario cannot have both stack_trace and metrics"
                )

            if not self.trial_id:
                errors.append("existing_strategy scenario requires trial_id")

            if not self.strategy_name:
                errors.append("existing_strategy scenario requires strategy_name")

            if self.investment_committee_instructions:
                errors.append(
                    "existing_strategy scenario cannot include investment_committee_instructions"
                )

        if errors:
            raise ValueError("; ".join(errors))

        return self


class AgentAcceptRequest(BaseModel):
    """Request model for accepting agent result.

    Attributes
    ----------
        session_id: Session ID of the agent run to accept
    """

    session_id: str = Field(..., description="Session ID of the agent run to accept")
```

#### Response Models (`api/agent/response_models.py`)

```python
"""Response models for the agent API endpoints.

This module defines Pydantic models for structuring API responses related to
agent operations.
"""

from pydantic import BaseModel
from typing import Optional


class AgentRunResponse(BaseModel):
    """Response model for agent run.

    Attributes
    ----------
        session_id: Session ID for the agent run
        run_number: Run number for this session
        code: Generated strategy code
        status: Status of the run (pending, completed, failed)
        error_message: Error message if the run failed
    """

    session_id: str
    run_number: int
    code: str
    status: str
    error_message: Optional[str] = None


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
```

#### Endpoints (`api/agent/endpoints.py`)

```python
"""Agent API endpoints.

This module contains all endpoints related to agent operations.
"""

import logging
import os
from typing import Dict, Any

import requests
from fastapi import APIRouter, HTTPException

from api.agent.requests_models import AgentRunRequest, AgentAcceptRequest
from api.agent.response_models import AgentRunResponse, AgentAcceptResponse
from api.agent.session_manager import SessionManager


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["agent"])

# Initialize components
session_manager = SessionManager()
AGENT_SERVICE_URL = os.getenv("AGENT_SERVICE_URL")


@router.post("/agent/run", response_model=AgentRunResponse)
def run_agent(request: AgentRunRequest):
    """Run a single iteration of the agent.

    State Flow:
    1. Load/create persistent AgentSession in backend
    2. Create ephemeral AgentState from session + request
    3. Call Agent Service internal API to process
    4. Extract results and update persistent session
    5. Return response to client

    Args
    ----
        request: The request containing scenario and context information.

    Returns
    -------
        AgentRunResponse: The generated code and session information.

    Raises
    ------
        HTTPException: If session is not found, agent service error occurs, or processing fails.
    """
    # Step 1: Load or create persistent session (backend is source of truth)
    if request.session_id:
        session = session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        session = session_manager.create_session()

    # Step 2: Create ephemeral AgentState from persistent session + request
    # This state will be sent to agent service and discarded after processing
    ephemeral_state = {
        "scenario": request.scenario,
        "session_id": session.session_id,
        "run_number": session.run_number,
        "investment_committee_instructions": (
            request.investment_committee_instructions
            or session.investment_committee_instructions
        ),
        "user_instructions": request.user_instructions or session.current_user_instructions,
        "code": request.code or session.current_code,
        "stack_trace": request.stack_trace or session.stack_trace,
        "metrics": request.metrics or session.metrics,
        "previous_codes": session.previous_codes,
        "previous_user_instructions": session.previous_user_instructions,
    }

    # Step 3: Call Agent Service internal API to process
    try:
        response = requests.post(
            f"{AGENT_SERVICE_URL}/internal/process",
            json=ephemeral_state,
            timeout=300.0  # Long timeout for LLM processing
        )
        response.raise_for_status()
        agent_result = response.json()

        # Step 4: Extract results and update persistent session
        session_manager.update_session(
            session.session_id,
            run_number=session.run_number + 1,  # Increment for next run
            current_code=agent_result["final_code"],
            previous_codes=(
                session.previous_codes + [session.current_code]
                if session.current_code else []
            ),
            current_user_instructions=request.user_instructions or session.current_user_instructions,
            previous_user_instructions=(
                session.previous_user_instructions + [request.user_instructions]
                if request.user_instructions else session.previous_user_instructions
            ),
            status=agent_result["status"],
        )

        if agent_result["status"] == "failed":
            raise HTTPException(
                status_code=400,
                detail=agent_result.get("error_message", "Agent run failed")
            )

        # Step 5: Return response to client
        return AgentRunResponse(
            session_id=session.session_id,
            run_number=session.run_number,  # Current run number (before increment)
            code=agent_result["final_code"],
            status=agent_result["status"],
            error_message=agent_result.get("error_message"),
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Agent service error: {str(e)}")
        raise HTTPException(
            status_code=502,
            detail=f"Agent service error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in agent run: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/agent/accept", response_model=AgentAcceptResponse)
def accept_agent_result(request: AgentAcceptRequest):
    """Accept the agent's result and save it as a strategy.

    Args
    ----
        request: The request containing the session ID to accept.

    Returns
    -------
        AgentAcceptResponse: The status and strategy information.

    Raises
    ------
        HTTPException: If session is not found, no code to accept, or strategy insertion fails.
    """
    session = session_manager.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.current_code:
        raise HTTPException(status_code=400, detail="No code to accept")

    # Call existing strategy insertion endpoint (internal to backend)
    try:
        response = requests.post(
            "http://localhost:8000/api/strategies/",  # Internal call
            json={"raw_code": session.current_code},
            timeout=30.0
        )
        response.raise_for_status()

        # The backend will handle versioning and storage
        # We can extract strategy info from response if available
        result = response.json()

        return AgentAcceptResponse(
            status="accepted",
            strategy_name=result.get("strategy_name", "unknown"),
            strategy_version=result.get("strategy_version", "unknown"),
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to insert strategy: {str(e)}")
        raise HTTPException(
            status_code=502,
            detail=f"Failed to insert strategy: {str(e)}"
        )
```

#### Router Registration (`api/main.py`)

```python
from api.agent.endpoints import router as agent_router

# Include routers from category modules
app.include_router(agent_router)
```

### Agent Service Internal API

The agent service exposes a minimal internal API for processing requests from the backend. This is a separate FastAPI application that runs as a microservice.

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List, Literal
from agent.graph import create_agent_graph

app = FastAPI(title="Reasoning Agent Service (Internal)")

# Initialize components
agent_graph = create_agent_graph()


class AgentProcessRequest(BaseModel):
    """Internal request model for agent processing.

    Attributes
    ----------
        scenario: The scenario type
        session_id: Session ID
        run_number: Run number
        investment_committee_instructions: Investment committee guidance
        user_instructions: User instructions
        code: Strategy code
        stack_trace: Error stacktrace
        metrics: Trial metrics
        previous_codes: Previous code versions
        previous_user_instructions: Previous user instructions
    """

    scenario: Literal["new_strategy", "existing_strategy"]
    session_id: str
    run_number: int
    investment_committee_instructions: Optional[str] = None
    user_instructions: Optional[str] = None
    code: Optional[str] = None
    stack_trace: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None
    previous_codes: List[str] = []
    previous_user_instructions: List[str] = []


class AgentProcessResponse(BaseModel):
    """Internal response model from agent processing.

    Attributes
    ----------
        final_code: Generated strategy code
        status: Status of processing (pending, completed, failed)
        error_message: Error message if processing failed
    """

    final_code: Optional[str]
    status: Literal["pending", "completed", "failed"]
    error_message: Optional[str] = None


@app.post("/internal/process", response_model=AgentProcessResponse)
def process_agent_request(request: AgentProcessRequest):
    """Internal endpoint for processing agent requests.

    This is called by the backend API. The agent service:
    1. Creates ephemeral AgentState from request
    2. Processes through LangGraph
    3. Returns results (no session management)

    Args
    ----
        request: The processing request from the backend.

    Returns
    -------
        AgentProcessResponse: The processing result with generated code.

    Raises
    ------
        HTTPException: If processing fails unexpectedly.
    """
    # Create ephemeral AgentState from request
    ephemeral_state: AgentState = {
        "scenario": request.scenario,
        "session_id": request.session_id,
        "run_number": request.run_number,
        "investment_committee_instructions": request.investment_committee_instructions,
        "user_instructions": request.user_instructions,
        "code": request.code,
        "stack_trace": request.stack_trace,
        "metrics": request.metrics,
        "previous_codes": request.previous_codes,
        "previous_user_instructions": request.previous_user_instructions,
        # Initialize ephemeral processing fields
        "assembled_context": None,
        "generated_code": None,
        "validation_errors": [],
        "validation_attempts": 0,
        "final_code": None,
        "status": "pending",
        "error_message": None,
    }

    # Process through LangGraph
    try:
        final_state = agent_graph.invoke(ephemeral_state)

        return AgentProcessResponse(
            final_code=final_state["final_code"],
            status=final_state["status"],
            error_message=final_state.get("error_message"),
        )

    except Exception as e:
        return AgentProcessResponse(
            final_code=None,
            status="failed",
            error_message=str(e),
        )
```

### Session Manager (Persistent State Store)

The `SessionManager` is located in the **Backend API** and is the **single source of truth** for persistent session state. It manages `AgentSession` objects that survive across multiple agent runs.

The session manager should be implemented in `api/agent/session_manager.py`:

```python
"""Session manager for agent operations.

This module manages persistent agent sessions that survive across multiple runs.
"""

from typing import Dict, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class AgentSession:
    """Persistent session state - single source of truth.

    This is stored in the backend and persists across multiple agent runs.
    Ephemeral AgentState is created from this at the start of each run.

    Attributes
    ----------
        session_id: Unique session identifier
        run_number: Current run number for this session
        current_code: Current generated code
        previous_codes: List of previous code versions
        current_user_instructions: Current user instructions
        previous_user_instructions: List of previous user instructions
        investment_committee_instructions: Investment committee guidance
        stack_trace: Error stacktrace (for existing_strategy scenario)
        metrics: Trial metrics (for existing_strategy scenario)
        status: Session status (pending, completed, failed)
        trial_id: Trial ID (for existing_strategy scenario)
        strategy_name: Strategy name (for existing_strategy scenario)
        created_at: Session creation timestamp
        updated_at: Session last update timestamp
    """

    session_id: str
    run_number: int = 1
    current_code: Optional[str] = None
    previous_codes: List[str] = field(default_factory=list)
    current_user_instructions: Optional[str] = None
    previous_user_instructions: List[str] = field(default_factory=list)
    investment_committee_instructions: Optional[str] = None
    stack_trace: Optional[str] = None
    metrics: Optional[Dict] = None
    status: str = "pending"
    trial_id: Optional[str] = None
    strategy_name: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


class SessionManager:
    """Manages persistent agent sessions in the backend.

    This is the single source of truth for session state.
    """

    def __init__(self):
        self._sessions: Dict[str, AgentSession] = {}

    def create_session(self) -> AgentSession:
        """Create a new persistent agent session.

        Returns
        -------
            AgentSession: The newly created session.
        """
        session = AgentSession(session_id=str(uuid.uuid4()))
        self._sessions[session.session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[AgentSession]:
        """Get an existing persistent session.

        Args
        ----
            session_id: The session ID to retrieve.

        Returns
        -------
            Optional[AgentSession]: The session if found, None otherwise.
        """
        return self._sessions.get(session_id)

    def update_session(self, session_id: str, **kwargs):
        """Update persistent session fields.

        Args
        ----
            session_id: The session ID to update.
            **kwargs: Fields to update.

        Raises
        ------
            ValueError: If session is not found.
        """
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")

        for key, value in kwargs.items():
            if hasattr(session, key):
                setattr(session, key, value)

        session.updated_at = datetime.utcnow()
```

---

## Code Examples

### Example 1: New Strategy from Investment Committee

```python
import requests

# Client request to Backend API with explicit scenario
request = {
    "scenario": "new_strategy",
    "investment_committee_instructions": """
    The investment committee recommends a momentum-based strategy:
    - Focus on assets showing strong upward price trends
    - Use a 20-period moving average crossover
    - Target assets with high trading volume
    - Implement risk management with 5% stop loss
    """
}

# Backend API processes (calls agent service internally) and generates code
response = requests.post("http://backend:8000/api/agent/run", json=request)
response.raise_for_status()
result = response.json()
# Returns: { "code": "...", "session_id": "...", "run_number": 1 }

# User accepts via Backend API
accept_response = requests.post("http://backend:8000/api/agent/accept", json={
    "session_id": result["session_id"]
})
accept_response.raise_for_status()
```

### Example 2: Fix Strategy with Stacktrace

```python
import requests

# Client request to Backend API with explicit existing_strategy scenario
request = {
    "scenario": "existing_strategy",
    "code": existing_strategy_code,
    "stack_trace": """
    Traceback (most recent call last):
      File "strategy.py", line 45, in generate_signals
        price = self.data.get_value_from_candle(exchange, pair, "CLOSE", -1)
    AttributeError: 'NoneType' object has no attribute 'get_value_from_candle'
    """,
    "trial_id": "trial_123",
    "strategy_name": "momentum_strategy"
}

# Backend API processes (calls agent service internally)
response = requests.post("http://backend:8000/api/agent/run", json=request)
response.raise_for_status()
result = response.json()
```

### Example 3: Improve Strategy with Metrics

```python
import requests

# Client request to Backend API with explicit existing_strategy scenario
request = {
    "scenario": "existing_strategy",
    "code": existing_strategy_code,
    "metrics": {
        "performance": [
            {"timestamp": 1234567890, "roi": -0.05, "net_profit": -500, "portfolio_value": 9500}
        ],
        "operations": [
            {"timestamp": 1234567890, "total_filled_orders": 10, "total_fees_paid": 50}
        ]
    },
    "user_instructions": "The strategy is losing money. Improve risk management and reduce trading frequency.",
    "trial_id": "trial_456",
    "strategy_name": "momentum_strategy"
}

# Backend API processes (calls agent service internally)
response = requests.post("http://backend:8000/api/agent/run", json=request)
response.raise_for_status()
result = response.json()
```

### Example 4: Iterative Refinement (New Strategy)

```python
import requests

# Run 1: Initial generation (Backend API)
response1 = requests.post("http://backend:8000/api/agent/run", json={
    "scenario": "new_strategy",
    "user_instructions": "Create a mean reversion strategy"
})
response1.raise_for_status()
result1 = response1.json()

# Run 2: Refinement (still new_strategy scenario, but with code from previous run)
response2 = requests.post("http://backend:8000/api/agent/run", json={
    "scenario": "new_strategy",
    "session_id": result1["session_id"],
    "code": result1["code"],  # Code from previous agent run
    "user_instructions": "Add volume filter to reduce false signals"
})
response2.raise_for_status()
result2 = response2.json()

# Run 3: Further refinement
response3 = requests.post("http://backend:8000/api/agent/run", json={
    "scenario": "new_strategy",
    "session_id": result2["session_id"],
    "code": result2["code"],  # Code from previous agent run
    "user_instructions": "Increase the lookback period to 30"
})
response3.raise_for_status()
result3 = response3.json()

# Accept final result via Backend API
accept_response = requests.post("http://backend:8000/api/agent/accept", json={
    "session_id": result3["session_id"]
})
accept_response.raise_for_status()
```

---

## Investment Committee Implementation (for illustration purposes only, will be implemented later)

### Investment Committee Graph

```python
from langgraph.graph import StateGraph
from typing import TypedDict, List

class InvestmentCommitteeState(TypedDict):
    market_context: str
    analyst_ideas: List[str]
    risk_assessments: List[str]
    chairperson_synthesis: str
    final_strategy: str

def create_investment_committee_graph():
    """Create LangGraph for investment committee."""

    workflow = StateGraph(InvestmentCommitteeState)

    workflow.add_node("analyst", analyst_node)
    workflow.add_node("risk_manager", risk_manager_node)
    workflow.add_node("chairperson", chairperson_node)
    workflow.add_node("consensus", consensus_node)

    workflow.set_entry_point("analyst")
    workflow.add_edge("analyst", "risk_manager")
    workflow.add_edge("risk_manager", "chairperson")
    workflow.add_edge("chairperson", "consensus")
    workflow.add_edge("consensus", END)

    return workflow.compile()

def analyst_node(state: InvestmentCommitteeState) -> InvestmentCommitteeState:
    """Analyst generates investment ideas."""

    from agent.prompts.investment_committee import ANALYST_PROMPT

    prompt = ANALYST_PROMPT.format(
        market_context=state.get('market_context', 'General market conditions')
    )

    llm = ChatOpenAI(model="gpt-4", temperature=0.7)
    response = llm.invoke(prompt)

    state["analyst_ideas"] = [response.content]
    return state

def risk_manager_node(state: InvestmentCommitteeState) -> InvestmentCommitteeState:
    """Risk manager evaluates ideas."""

    from agent.prompts.investment_committee import RISK_MANAGER_PROMPT

    ideas = state.get("analyst_ideas", [])

    prompt = RISK_MANAGER_PROMPT.format(
        analyst_ideas="\n".join(ideas)
    )

    llm = ChatOpenAI(model="gpt-4", temperature=0.5)
    response = llm.invoke(prompt)

    state["risk_assessments"] = [response.content]
    return state

def chairperson_node(state: InvestmentCommitteeState) -> InvestmentCommitteeState:
    """Chairperson synthesizes inputs."""

    from agent.prompts.investment_committee import CHAIRPERSON_PROMPT

    ideas = state.get("analyst_ideas", [])
    risks = state.get("risk_assessments", [])

    prompt = CHAIRPERSON_PROMPT.format(
        analyst_ideas="\n".join(ideas),
        risk_assessments="\n".join(risks)
    )

    llm = ChatOpenAI(model="gpt-4", temperature=0.6)
    response = llm.invoke(prompt)

    state["chairperson_synthesis"] = response.content
    return state

def consensus_node(state: InvestmentCommitteeState) -> InvestmentCommitteeState:
    """Generate final consensus strategy."""

    from agent.prompts.investment_committee import CONSENSUS_PROMPT

    synthesis = state.get("chairperson_synthesis", "")

    prompt = CONSENSUS_PROMPT.format(
        chairperson_synthesis=synthesis
    )

    llm = ChatOpenAI(model="gpt-4", temperature=0.3)
    response = llm.invoke(prompt)

    state["final_strategy"] = response.content
    return state
```

### Integration with Agent

```python
def run_investment_committee(market_context: Optional[str] = None) -> str:
    """Run investment committee and return strategy description."""

    committee_graph = create_investment_committee_graph()

    initial_state: InvestmentCommitteeState = {
        "market_context": market_context or "Current market conditions",
        "analyst_ideas": [],
        "risk_assessments": [],
        "chairperson_synthesis": "",
        "final_strategy": "",
    }

    final_state = committee_graph.invoke(initial_state)
    return final_state["final_strategy"]
```

---

## Error Handling and Edge Cases

### Temporal Mismatch in Stacktraces

When handling stacktraces from run 2+ in the "Code + Stacktrace + Instructions" scenario, the agent must understand that the error occurred in a previous version of the code. This is handled in the context assembly:

```python
if state.get("stack_trace") and state.get("run_number", 1) > 1:
    context_parts.append(
        "**Important Temporal Context**: The stacktrace provided is from a trial "
        "executed on a PREVIOUS version of this code (before your modifications). "
        "Use it to understand what errors to avoid, but note that the current code "
        "may have already addressed some of these issues."
    )
```

### Validation Retry Limits

The agent has a maximum number of validation retry attempts (default: 3). If validation fails after all retries, the run is marked as failed and the user must provide new instructions.

### Code Formatting

The agent must handle various code formats from the LLM:
- Markdown code blocks (```python ... ```)
- Plain code
- Code with extra whitespace

The code generation node strips these appropriately.

---

## Future Enhancements

1. **External Knowledge Integration**: Add tools for the Investment Committee to fetch real-time market data, news, and analysis
2. **Code Quality Metrics**: Beyond syntax validation, add code quality checks (complexity, best practices)
3. **Strategy Testing**: Automatically run generated strategies through a validation trial before returning
4. **Multi-LLM Support**: Allow configuration of different LLMs for different roles
5. **Streaming Responses**: Support streaming code generation for better UX
6. **Version Comparison**: Show diffs between strategy versions
7. **Rollback Capability**: Allow reverting to previous strategy versions
8. **Enhanced Import Validation**: Use the copied codebase to perform more thorough import and type validation
9. **Code Diff Context**: When modifying existing strategies, include diff context showing what changed

---

## Deployment Considerations

### Environment Variables

Environment variables are mounted via `docker-compose.yml` in the `environment:` section of each service. The backend API reads these variables using `os.getenv()`, following the pattern used throughout the codebase.

**Backend API (`api` service in docker-compose.yml):**
```yaml
environment:
  - AGENT_SERVICE_URL=http://agent-service:8001
```

The backend API accesses this via:
```python
AGENT_SERVICE_URL = os.getenv("AGENT_SERVICE_URL")
```

**Agent Service:**
```bash
# LLM Configuration
OPENAI_API_KEY=...

```

**Note**: The `AGENT_SERVICE_URL` environment variable is mounted in the `api` service's `environment:` section in `docker-compose.yml`, following the same pattern as other service URLs (e.g., `REDIS_HOST`, `POSTGRES_HOST`).


### Docker Configuration

The agent service Dockerfile copies comprehensive codebase files from the trading engine at build time:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy agent service code (including prompts)
COPY agent/ .

# Copy comprehensive codebase from trading engine
# This includes interfaces, implementations, and example strategies
# Structure mirrors the original for proper imports

# Base strategy and parameters
COPY deepalpharesearch/strategy/strategy.py /app/codebase/deepalpharesearch/strategy/strategy.py

# Trading modules
COPY deepalpharesearch/trading/order.py /app/codebase/deepalpharesearch/trading/order.py
COPY deepalpharesearch/trading/signal.py /app/codebase/deepalpharesearch/trading/signal.py
COPY deepalpharesearch/trading/enums.py /app/codebase/deepalpharesearch/trading/enums.py

# Data module
COPY deepalpharesearch/data/market_data.py /app/codebase/deepalpharesearch/data/market_data.py

# Shared utilities
COPY shared/logging/logs.py /app/codebase/shared/logging/logs.py

# Example strategy implementations (for reference patterns)
COPY deepalpharesearch/strategy/example_implementations/ /app/codebase/deepalpharesearch/strategy/example_implementations/

# Create __init__.py files for proper package structure
RUN mkdir -p /app/codebase/deepalpharesearch/strategy && \
    mkdir -p /app/codebase/deepalpharesearch/trading && \
    mkdir -p /app/codebase/deepalpharesearch/data && \
    mkdir -p /app/codebase/shared/logging && \
    touch /app/codebase/__init__.py && \
    touch /app/codebase/deepalpharesearch/__init__.py && \
    touch /app/codebase/deepalpharesearch/strategy/__init__.py && \
    touch /app/codebase/deepalpharesearch/trading/__init__.py && \
    touch /app/codebase/deepalpharesearch/data/__init__.py && \
    touch /app/codebase/shared/__init__.py && \
    touch /app/codebase/shared/logging/__init__.py

# Set PYTHONPATH so codebase can be imported for validation
ENV PYTHONPATH=/app/codebase:$PYTHONPATH

CMD ["uvicorn", "agent.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

**Note**: The codebase files are copied at **build time**, not runtime. This ensures:
- Agent container is self-contained
- No runtime dependencies on trading engine codebase
- Code is available for LLM context and import validation
- Any code changes are automatically reflected when rebuilding the container
- Clean separation between services

### Requirements

**Backend API** (add to `api/requirements.txt`):
```txt
requests>=2.31.0
```

**Agent Service** (`agent/requirements.txt`):
```txt
fastapi>=0.104.0
langchain>=0.1.0
langchain-openai>=0.0.5
langgraph>=0.0.20
pydantic>=2.0.0
```

**Note**: The agent service must include dependencies required by the copied codebase files.
Since the codebase includes actual class definitions (not just stubs), dependencies like:
- `pydantic` (for BaseStrategyParameters)
- Any other dependencies used by the copied files

These should be included in the agent's requirements.txt to ensure the copied code can be
imported for validation purposes. The agent doesn't need the full trading engine runtime
dependencies, but it does need the dependencies of the copied interface and example files.

---

## Observability

### Overview

The observability system provides comprehensive tracking and monitoring of agent execution without requiring external services. It captures node execution details, LLM call metadata, and aggregate metrics, storing them in the persistent `AgentSession` for querying and analysis.

### Design Principles

- **No External Dependencies**: All observability data is stored in the persistent `AgentSession` and structured logs
- **Per-Run Granularity**: Each agent run has its own observability data, allowing analysis of individual runs and trends over time
- **Non-Intrusive**: Uses LangGraph callbacks and LLM wrappers to minimize code changes
- **Queryable**: Provides API endpoints to retrieve observability data for analysis
- **Structured Logging**: Uses JSON-formatted logs for real-time debugging and analysis

### Observability Data Structure

#### Per-Run Observability Data

Each run captures the following information:

```python
{
    "run_number": 1,
    "started_at": "2024-01-01T12:00:00Z",
    "completed_at": "2024-01-01T12:00:05Z",
    "duration_seconds": 5.2,
    "node_executions": [
        {
            "node_name": "validate_context",
            "started_at": "2024-01-01T12:00:00Z",
            "completed_at": "2024-01-01T12:00:00.1Z",
            "duration_seconds": 0.1,
            "input_state_keys": ["scenario", "session_id", "user_instructions"],
            "output_state_keys": ["status"],
            "success": true,
            "error": null
        },
        {
            "node_name": "assemble_context",
            "started_at": "2024-01-01T12:00:00.1Z",
            "completed_at": "2024-01-01T12:00:00.5Z",
            "duration_seconds": 0.4,
            "input_state_keys": ["user_instructions", "code"],
            "output_state_keys": ["assembled_context"],
            "success": true,
            "error": null
        },
        {
            "node_name": "generate_code",
            "started_at": "2024-01-01T12:00:01Z",
            "completed_at": "2024-01-01T12:00:04Z",
            "duration_seconds": 3.0,
            "input_state_keys": ["assembled_context"],
            "output_state_keys": ["generated_code"],
            "success": true,
            "error": null
        },
        {
            "node_name": "validate_code",
            "started_at": "2024-01-01T12:00:04Z",
            "completed_at": "2024-01-01T12:00:05Z",
            "duration_seconds": 1.0,
            "input_state_keys": ["generated_code"],
            "output_state_keys": ["final_code", "status", "validation_errors"],
            "success": true,
            "error": null
        }
    ],
    "llm_calls": [
        {
            "call_id": "llm_001",
            "node_name": "generate_code",
            "model": "gpt-4",
            "input_tokens": 2500,
            "output_tokens": 800,
            "total_tokens": 3300,
            "latency_seconds": 2.8,
            "timestamp": "2024-01-01T12:00:02Z",
            "prompt_length": 8500,  # Characters
            "response_length": 2500  # Characters
        }
    ],
    "aggregate_metrics": {
        "total_llm_calls": 1,
        "total_input_tokens": 2500,
        "total_output_tokens": 800,
        "total_tokens": 3300,
        "total_llm_latency_seconds": 2.8,
        "validation_attempts": 1,
        "nodes_executed": 4,
        "total_duration_seconds": 5.2
    }
}
```

### Implementation Architecture

#### Extended AgentState (Ephemeral)

Add observability tracking fields to the ephemeral `AgentState`:

```python
class AgentState(TypedDict):
    # ... existing fields ...

    # Observability (ephemeral - collected during run)
    node_executions: List[Dict[str, Any]]  # Track each node execution
    llm_calls: List[Dict[str, Any]]  # Track each LLM call
    run_metrics: Dict[str, Any]  # Aggregate metrics for the run
    run_started_at: Optional[str]  # ISO timestamp
```

#### Extended AgentSession (Persistent)

Add observability storage to the persistent `AgentSession`:

```python
@dataclass
class AgentSession:
    # ... existing fields ...

    # Observability data: Dict[run_number, RunObservability]
    observability: Dict[int, Dict[str, Any]] = field(default_factory=dict)
```

### Observability Module

Create `agent/observability.py` with tracking utilities:

```python
"""Observability tracking utilities for agent execution."""

import time
from datetime import datetime
from typing import Dict, Any, List, Callable
from functools import wraps
from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel


def track_node_execution(node_name: str):
    """Decorator to track node execution timing and state changes.

    Args
    ----
        node_name: Name of the node being tracked

    Returns
    -------
        Decorated function that tracks execution
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(state: Dict[str, Any]) -> Dict[str, Any]:
            started_at = datetime.utcnow().isoformat()
            start_time = time.time()

            # Capture input state keys (non-None values)
            input_keys = [k for k, v in state.items() if v is not None]

            try:
                result = func(state)
                success = True
                error = None
            except Exception as e:
                success = False
                error = str(e)
                result = state
                raise

            completed_at = datetime.utcnow().isoformat()
            duration = time.time() - start_time

            # Capture output state keys (new or changed values)
            output_keys = [k for k, v in result.items()
                          if k not in state or state[k] != v]

            # Record node execution
            node_execution = {
                "node_name": node_name,
                "started_at": started_at,
                "completed_at": completed_at,
                "duration_seconds": round(duration, 3),
                "input_state_keys": input_keys,
                "output_state_keys": output_keys,
                "success": success,
                "error": error
            }

            # Append to state's node_executions list
            if "node_executions" not in result:
                result["node_executions"] = []
            result["node_executions"].append(node_execution)

            return result
        return wrapper
    return decorator


class ObservableChatOpenAI(ChatOpenAI):
    """Wrapper around ChatOpenAI that tracks token usage and latency."""

    def invoke(self, *args, **kwargs):
        """Invoke LLM and track observability metrics."""
        import time
        from datetime import datetime

        started_at = datetime.utcnow().isoformat()
        start_time = time.time()

        # Call parent invoke
        response = super().invoke(*args, **kwargs)

        completed_at = datetime.utcnow().isoformat()
        latency = time.time() - start_time

        # Extract token usage from response metadata
        # LangChain OpenAI responses include usage_metadata
        usage_metadata = getattr(response, 'response_metadata', {}).get('token_usage', {})

        input_tokens = usage_metadata.get('prompt_tokens', 0)
        output_tokens = usage_metadata.get('completion_tokens', 0)
        total_tokens = usage_metadata.get('total_tokens', 0)

        # Store observability data in response for later extraction
        response._observability_data = {
            "model": self.model_name,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "latency_seconds": round(latency, 3),
            "timestamp": started_at,
            "prompt_length": len(str(args[0])) if args else 0,
            "response_length": len(response.content) if hasattr(response, 'content') else 0
        }

        return response


def aggregate_run_metrics(state: Dict[str, Any]) -> Dict[str, Any]:
    """Aggregate observability metrics for a run.

    Args
    ----
        state: AgentState with node_executions and llm_calls

    Returns
    -------
        Dictionary with aggregate metrics
    """
    node_executions = state.get("node_executions", [])
    llm_calls = state.get("llm_calls", [])

    total_llm_calls = len(llm_calls)
    total_input_tokens = sum(call.get("input_tokens", 0) for call in llm_calls)
    total_output_tokens = sum(call.get("output_tokens", 0) for call in llm_calls)
    total_tokens = sum(call.get("total_tokens", 0) for call in llm_calls)
    total_llm_latency = sum(call.get("latency_seconds", 0) for call in llm_calls)

    validation_attempts = state.get("validation_attempts", 0)
    nodes_executed = len(node_executions)

    run_started = state.get("run_started_at")
    run_completed = datetime.utcnow().isoformat()
    total_duration = None
    if run_started:
        # Calculate total duration from timestamps
        from dateutil.parser import parse
        start_dt = parse(run_started)
        end_dt = parse(run_completed)
        total_duration = (end_dt - start_dt).total_seconds()

    return {
        "total_llm_calls": total_llm_calls,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_tokens": total_tokens,
        "total_llm_latency_seconds": round(total_llm_latency, 3),
        "validation_attempts": validation_attempts,
        "nodes_executed": nodes_executed,
        "total_duration_seconds": round(total_duration, 3) if total_duration else None
    }
```

### Integration with LangGraph Nodes

Modify node implementations to use observability tracking:

```python
from agent.observability import track_node_execution, ObservableChatOpenAI

@track_node_execution("validate_context")
def validate_context_node(state: AgentState) -> AgentState:
    """Validate that the context combination is valid for the explicit scenario."""
    # ... existing implementation ...

@track_node_execution("assemble_context")
def assemble_context_node(state: AgentState) -> AgentState:
    """Assemble all context into a formatted prompt."""
    # ... existing implementation ...

@track_node_execution("generate_code")
def generate_code_node(state: AgentState) -> AgentState:
    """Generate or modify strategy code using LLM."""
    from agent.config import get_config
    from agent.prompts.strategy_generation import (
        STRATEGY_GENERATION_SYSTEM,
        STRATEGY_GENERATION_HUMAN,
        SCENARIO_INSTRUCTION_NEW_STRATEGY,
        SCENARIO_INSTRUCTION_EXISTING_STRATEGY,
    )

    config = get_config()
    # Use ObservableChatOpenAI instead of ChatOpenAI
    llm = ObservableChatOpenAI(model=config.llm_model, temperature=config.llm_temperature)

    # ... existing code generation logic ...

    # Generate code
    response = llm.invoke(prompt)

    # Extract observability data from response
    llm_call_data = getattr(response, '_observability_data', {})
    llm_call_data["call_id"] = f"llm_{len(state.get('llm_calls', [])) + 1:03d}"
    llm_call_data["node_name"] = "generate_code"

    # Store LLM call data in state
    if "llm_calls" not in state:
        state["llm_calls"] = []
    state["llm_calls"].append(llm_call_data)

    generated_code = response.content.strip()
    # ... rest of existing implementation ...
```

### Persisting Observability Data

Update the agent service to persist observability data after each run:

```python
@app.post("/internal/process", response_model=AgentProcessResponse)
def process_agent_request(request: AgentProcessRequest):
    """Internal endpoint for processing agent requests."""
    from agent.observability import aggregate_run_metrics
    from datetime import datetime

    # Create ephemeral AgentState from request
    ephemeral_state: AgentState = {
        # ... existing fields ...
        "node_executions": [],
        "llm_calls": [],
        "run_metrics": {},
        "run_started_at": datetime.utcnow().isoformat(),
    }

    # Process through LangGraph
    try:
        final_state = agent_graph.invoke(ephemeral_state)

        # Aggregate metrics
        run_metrics = aggregate_run_metrics(final_state)
        final_state["run_metrics"] = run_metrics

        # Prepare observability data for persistence
        observability_data = {
            "run_number": final_state["run_number"],
            "started_at": final_state["run_started_at"],
            "completed_at": datetime.utcnow().isoformat(),
            "duration_seconds": run_metrics.get("total_duration_seconds"),
            "node_executions": final_state.get("node_executions", []),
            "llm_calls": final_state.get("llm_calls", []),
            "aggregate_metrics": run_metrics
        }

        return AgentProcessResponse(
            final_code=final_state["final_code"],
            status=final_state["status"],
            error_message=final_state.get("error_message"),
            observability=observability_data  # Include in response
        )
    except Exception as e:
        # ... error handling ...
```

Update `AgentProcessResponse` to include observability:

```python
class AgentProcessResponse(BaseModel):
    """Internal response model from agent processing."""

    final_code: Optional[str]
    status: Literal["pending", "completed", "failed"]
    error_message: Optional[str] = None
    observability: Optional[Dict[str, Any]] = None  # Add observability data
```

Update backend to persist observability in session:

```python
@router.post("/agent/run", response_model=AgentRunResponse)
def run_agent(request: AgentRunRequest):
    """Run a single iteration of the agent."""
    # ... existing code ...

    # Step 4: Extract results and update persistent session
    session_manager.update_session(
        session.session_id,
        run_number=session.run_number + 1,
        current_code=agent_result["final_code"],
        # ... other fields ...
        status=agent_result["status"],
    )

    # Store observability data
    if agent_result.get("observability"):
        observability = session.observability or {}
        observability[session.run_number] = agent_result["observability"]
        session_manager.update_session(
            session.session_id,
            observability=observability
        )

    # ... rest of existing code ...
```

### Observability API Endpoint

Add endpoint to retrieve observability data:

#### Response Model (`api/agent/response_models.py`)

```python
class AgentObservabilityResponse(BaseModel):
    """Response model for agent observability data.

    Attributes
    ----------
        session_id: Session ID
        observability: Dictionary mapping run_number to observability data
    """

    session_id: str
    observability: Dict[int, Dict[str, Any]]
```

#### Endpoint (`api/agent/endpoints.py`)

```python
@router.get("/agent/{session_id}/observability", response_model=AgentObservabilityResponse)
def get_agent_observability(session_id: str):
    """Get observability data for an agent session.

    Args
    ----
        session_id: Session ID to retrieve observability for

    Returns
    -------
        AgentObservabilityResponse: Observability data for all runs in the session

    Raises
    ------
        HTTPException: If session is not found
    """
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return AgentObservabilityResponse(
        session_id=session_id,
        observability=session.observability or {}
    )
```

### Structured Logging

Add structured JSON logging for real-time observability:

```python
import json
import logging

# Configure structured logger
structured_logger = logging.getLogger("agent.observability")
structured_logger.setLevel(logging.INFO)

def log_node_execution(node_name: str, execution_data: Dict[str, Any], session_id: str):
    """Log node execution as structured JSON."""
    log_entry = {
        "event_type": "node_execution",
        "session_id": session_id,
        "node_name": node_name,
        **execution_data
    }
    structured_logger.info(json.dumps(log_entry))

def log_llm_call(call_data: Dict[str, Any], session_id: str):
    """Log LLM call as structured JSON."""
    log_entry = {
        "event_type": "llm_call",
        "session_id": session_id,
        **call_data
    }
    structured_logger.info(json.dumps(log_entry))
```

### File Structure

```
agent/
├── observability.py          # Observability tracking utilities
│   ├── track_node_execution()  # Decorator for node tracking
│   ├── ObservableChatOpenAI    # LLM wrapper with tracking
│   ├── aggregate_run_metrics() # Compute run metrics
│   └── log_node_execution()    # Structured logging
├── graph.py                   # Modified nodes with observability
└── ...

api/
├── agent/
│   ├── endpoints.py           # Add GET /agent/{session_id}/observability
│   └── response_models.py     # Add AgentObservabilityResponse
└── ...
```

### Usage Examples

#### Retrieve Observability Data

```python
import requests

# Get observability data for a session
response = requests.get("http://backend:8000/api/agent/{session_id}/observability")
response.raise_for_status()
observability = response.json()

# Access specific run data
run_1_data = observability["observability"][1]
print(f"Run 1 total tokens: {run_1_data['aggregate_metrics']['total_tokens']}")
print(f"Run 1 LLM calls: {run_1_data['aggregate_metrics']['total_llm_calls']}")

# Access node execution details
for node_exec in run_1_data["node_executions"]:
    print(f"{node_exec['node_name']}: {node_exec['duration_seconds']}s")

# Access LLM call details
for llm_call in run_1_data["llm_calls"]:
    print(f"Model: {llm_call['model']}, Tokens: {llm_call['total_tokens']}")
```

### Benefits

- **Simple**: No external services required, uses existing session storage
- **Non-Intrusive**: Minimal code changes, uses decorators and wrappers
- **Queryable**: API endpoint provides easy access to observability data
- **Debuggable**: Structured logs enable real-time analysis
- **Extensible**: Easy to add more metrics (e.g., code quality, validation patterns)
- **Per-Run Granularity**: Track individual runs and identify patterns over time

### Future Enhancements

1. **Metrics Aggregation**: Add endpoints for cross-session metrics (average tokens per run, success rates)
2. **Cost Tracking**: Calculate and track estimated costs per run based on token usage

---
