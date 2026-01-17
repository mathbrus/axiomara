from typing import List, Dict, Any, Optional
from shared.logging.logs import LogKey
import json
import re
from datetime import datetime, timezone


def parse_agent_runs(raw_logs: str) -> List[dict]:
    """Parse run boundaries and metadata from agent session logs.
    
    Extracts individual runs from a session log file by finding run boundary markers.
    Uses LogKey markers (AGENT_RUN_START, AGENT_RUN_COMPLETE) similar to how
    trials parsing uses LogKey.TRIAL_START and LogKey.TRIAL_COMPLETE.
    
    Args:
    ----
        raw_logs: The complete session log file (may contain multiple runs)
    
    Returns:
    -------
        List of run dictionaries, ordered by run_number, each containing:
        - run_number: int
        - started_at: ISO timestamp
        - completed_at: ISO timestamp
        - duration_seconds: float
        - aggregate_metrics: dict (extracted from AGENT_RUN_COMPLETE marker)
    
    Raises:
    ------
        ValueError: If log format is invalid, runs are incomplete, or duplicate run_numbers exist
    """
    start_logkey = LogKey.AGENT_RUN_START.value
    complete_logkey = LogKey.AGENT_RUN_COMPLETE.value
    
    # Dictionary to store run data by run_number
    runs_dict: Dict[int, dict] = {}
    
    for line in raw_logs.split("\n"):
        # Parse AGENT_RUN_START markers
        if f"[{start_logkey}]" in line:
            # Extract the data part after the log key
            data_start = (
                line.find(f"[{start_logkey}]")
                + len(f"[{start_logkey}]")
                + 1
            )
            data_part = line[data_start:].strip()
            
            # Split semicolon-separated values: session_id;run_number;started_at_iso;llm_config_json
            parts = data_part.split(";")
            session_id, run_number_str, started_at, llm_config_json = [p.strip() for p in parts]
            run_number = int(run_number_str)
            
            # Parse llm_config from JSON
            llm_config = json.loads(llm_config_json)
            
            # Fail on duplicate run_number
            if run_number in runs_dict:
                raise ValueError(f"Duplicate AGENT_RUN_START found for run_number {run_number}")
            
            runs_dict[run_number] = {
                "run_number": run_number,
                "started_at": started_at,
                "completed_at": None,
                "duration_seconds": 0.0,
                "aggregate_metrics": {},
                "llm_config": llm_config
            }
        
        # Parse AGENT_RUN_COMPLETE markers
        elif f"[{complete_logkey}]" in line:
            # Extract the data part after the log key
            data_start = (
                line.find(f"[{complete_logkey}]")
                + len(f"[{complete_logkey}]")
                + 1
            )
            data_part = line[data_start:].strip()
            
            # Split semicolon-separated values:
            # session_id;run_number;started_at_iso;completed_at_iso;duration_seconds;
            # nodes_executed;llm_calls;input_tokens;output_tokens;total_tokens;code_validation_attempts
            parts = data_part.split(";")
            (
                session_id,
                run_number_str,
                started_at,
                completed_at,
                duration_seconds_str,
                nodes_executed_str,
                llm_calls_str,
                input_tokens_str,
                output_tokens_str,
                total_tokens_str,
                code_validation_attempts_str,
            ) = [p.strip() for p in parts]
            
            run_number = int(run_number_str)
            
            # Require START before COMPLETE
            if run_number not in runs_dict:
                raise ValueError(f"AGENT_RUN_COMPLETE found for run_number {run_number} without corresponding AGENT_RUN_START")
            
            # Fail if already completed
            if runs_dict[run_number]["completed_at"] is not None:
                raise ValueError(f"Duplicate AGENT_RUN_COMPLETE found for run_number {run_number}")
            
            runs_dict[run_number]["completed_at"] = completed_at
            runs_dict[run_number]["duration_seconds"] = float(duration_seconds_str)
            runs_dict[run_number]["aggregate_metrics"] = {
                "nodes_executed": int(nodes_executed_str),
                "llm_calls": int(llm_calls_str),
                "input_tokens": int(input_tokens_str),
                "output_tokens": int(output_tokens_str),
                "total_tokens": int(total_tokens_str),
                "code_validation_attempts": int(code_validation_attempts_str),
            }
    
    # Convert to list, ordered by run_number
    runs = [runs_dict[run_num] for run_num in sorted(runs_dict.keys())]
    
    # Fail on incomplete runs
    for run in runs:
        if run["completed_at"] is None:
            raise ValueError(f"Run {run['run_number']} is missing AGENT_RUN_COMPLETE marker")
        if run["started_at"] is None:
            raise ValueError(f"Run {run['run_number']} is missing AGENT_RUN_START marker")
    
    return runs


def parse_agent_node_metrics(raw_logs: str) -> dict:
    """Parse node execution metrics from agent logs.
    
    Uses both LogKey markers (for run boundaries) and JSON events (for detailed metrics).
    Similar pattern to parse_trial_performance_metrics() which uses LogKey.TRIAL_PERFORMANCE_METRICS.
    
    Returns:
    -------
        Dictionary with:
        - timestamp: List of timestamps (Unix timestamps in milliseconds)
        - nodes_executed: List of cumulative node counts
        - total_duration_seconds: List of cumulative durations
        - code_validation_attempts: List of cumulative code validation attempts
    
    Raises:
    ------
        ValueError: If log format is invalid, events occur outside run boundaries, or required fields are missing
        json.JSONDecodeError: If JSON parsing fails
    """
    start_logkey = LogKey.AGENT_RUN_START.value
    complete_logkey = LogKey.AGENT_RUN_COMPLETE.value
    
    metrics = {
        "timestamp": [],
        "nodes_executed": [],
        "total_duration_seconds": [],
        "code_validation_attempts": [],
    }
    
    # Track cumulative metrics
    cumulative_nodes = 0
    cumulative_duration = 0.0
    cumulative_code_validation_attempts = 0
    
    # Track current run boundaries to filter events
    in_run = False
    
    for line in raw_logs.split("\n"):
        # Check for run start marker
        if f"[{start_logkey}]" in line:
            in_run = True
        
        # Check for run complete marker
        elif f"[{complete_logkey}]" in line:
            in_run = False
        
        # Parse JSON log entries for node execution and validation error events
        elif in_run:
            # Extract JSON from the line (assume valid JSON format)
            json_match = re.search(r'\{.*\}', line)
            if not json_match:
                continue
            
            json_str = json_match.group(0)
            event = json.loads(json_str)  # Will raise JSONDecodeError if invalid
            
            event_type = event["event_type"]  # Will raise KeyError if missing
            
            # Process node execution events
            if event_type == "node_execution":
                # Require started_at field
                timestamp_str = event["started_at"]  # Will raise KeyError if missing
                
                # Parse ISO format timestamp (assume proper format with timezone)
                if timestamp_str.endswith('Z'):
                    timestamp_str = timestamp_str[:-1] + '+00:00'
                dt = datetime.fromisoformat(timestamp_str)  # Will raise ValueError if invalid
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                timestamp_ms = int(dt.timestamp() * 1000)
                
                # Extract duration (assume numeric)
                duration = float(event["duration_seconds"])  # Will raise KeyError/ValueError if missing/invalid
                
                cumulative_nodes += 1
                cumulative_duration += duration
                
                metrics["timestamp"].append(timestamp_ms)
                metrics["nodes_executed"].append(cumulative_nodes)
                metrics["total_duration_seconds"].append(round(cumulative_duration, 3))
                metrics["code_validation_attempts"].append(cumulative_code_validation_attempts)
            
            # Process code validation error events
            elif event_type == "code_validation_error":
                cumulative_code_validation_attempts += 1
                
                # Require started_at field
                timestamp_str = event["started_at"]  # Will raise KeyError if missing
                
                # Parse ISO format timestamp (assume proper format with timezone)
                if timestamp_str.endswith('Z'):
                    timestamp_str = timestamp_str[:-1] + '+00:00'
                dt = datetime.fromisoformat(timestamp_str)  # Will raise ValueError if invalid
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                timestamp_ms = int(dt.timestamp() * 1000)
                
                # Create new entry for validation error
                metrics["timestamp"].append(timestamp_ms)
                metrics["nodes_executed"].append(cumulative_nodes)
                metrics["total_duration_seconds"].append(round(cumulative_duration, 3))
                metrics["code_validation_attempts"].append(cumulative_code_validation_attempts)
        
        # Fail if events occur outside run boundaries
        elif re.search(r'\{.*"event_type".*\}', line):
            raise ValueError(f"Found JSON event outside run boundaries: {line[:100]}")
    
    return metrics


def parse_agent_llm_calls(raw_logs: str) -> Dict[int, List[Dict[str, Any]]]:
    """Parse LLM call events from agent logs, grouped by run_number.
    
    Extracts detailed LLM call information including prompts and generated code
    from structured JSON log entries with event_type="llm_call".
    
    Args:
    ----
        raw_logs: The complete session log file (may contain multiple runs)
    
    Returns:
    -------
        Dictionary mapping run_number to list of LLM call dictionaries.
        Each LLM call dict contains:
        - model: str
        - input_tokens: int
        - output_tokens: int
        - total_tokens: int
        - latency_seconds: float
        - timestamp: str (ISO format)
        - prompt_length: int
        - response_length: int
        - system_prompt: Optional[str]
        - user_prompt: Optional[str]
        - generated_code: Optional[str]
        - Any other fields from the LLM call metadata
    
    Raises:
    ------
        ValueError: If log format is invalid, run markers are malformed, or events occur outside run boundaries
        json.JSONDecodeError: If JSON parsing fails
        KeyError: If required fields are missing
    """
    start_logkey = LogKey.AGENT_RUN_START.value
    complete_logkey = LogKey.AGENT_RUN_COMPLETE.value
    
    # Dictionary to store LLM calls by run_number
    llm_calls_by_run: Dict[int, List[Dict[str, Any]]] = {}
    
    # Track current run_number and whether we're inside a run
    current_run_number: Optional[int] = None
    in_run = False
    
    for line in raw_logs.split("\n"):
        # Check for run start marker
        if f"[{start_logkey}]" in line:
            # Extract run_number from the marker
            data_start = (
                line.find(f"[{start_logkey}]")
                + len(f"[{start_logkey}]")
                + 1
            )
            data_part = line[data_start:].strip()
            parts = data_part.split(";")
            
            run_number_str = parts[1].strip()
            current_run_number = int(run_number_str)  # Will raise ValueError if not an integer
            in_run = True
            if current_run_number not in llm_calls_by_run:
                llm_calls_by_run[current_run_number] = []
        
        # Check for run complete marker
        elif f"[{complete_logkey}]" in line:
            in_run = False
            current_run_number = None
        
        # Parse JSON log entries for LLM call events
        elif in_run and current_run_number is not None:
            # Extract JSON from the line (assume valid JSON format)
            json_match = re.search(r'\{.*\}', line)
            
            json_str = json_match.group(0)
            event = json.loads(json_str)  # Will raise JSONDecodeError if invalid
            
            event_type = event["event_type"]  # Will raise KeyError if missing
            
            # Process LLM call events
            if event_type == "llm_call":
                # Extract LLM call data (all fields except event_type, session_id, run_number)
                llm_call_data = {
                    k: v for k, v in event.items()
                    if k not in ("event_type", "session_id", "run_number")
                }
                llm_calls_by_run[current_run_number].append(llm_call_data)
        
        # Fail if events occur outside run boundaries
        elif re.search(r'\{.*"event_type".*"llm_call".*\}', line):
            raise ValueError(f"Found LLM call event outside run boundaries: {line[:100]}")
    
    return llm_calls_by_run


def aggregate_session_metrics_from_runs(runs: List[dict]) -> dict:
    """Aggregate metrics across all runs in a session.
    
    This function provides reusable aggregation logic that can be used by both
    the metadata endpoint and any other code that needs session-level totals.
    Replaces the old `aggregate_session_metrics()` from `api/agent/utils.py`.
    
    Args:
    ----
        runs: List of run dictionaries (from parse_agent_runs())
    
    Returns:
    -------
        Dictionary with session-level aggregated metrics:
        - total_runs: int
        - total_input_tokens: int
        - total_output_tokens: int
        - total_tokens: int
        - total_llm_calls: int
        - total_nodes_executed: int
        - total_duration_seconds: float
        - total_code_validation_attempts: int
    
    Returns:
    -------
        Dictionary with session-level aggregated metrics:
        - total_runs: int
        - total_input_tokens: int
        - total_output_tokens: int
        - total_tokens: int
        - total_llm_calls: int
        - total_nodes_executed: int
        - total_duration_seconds: float
        - total_code_validation_attempts: int
    """
    if not runs:
        return {
            "total_runs": 0,
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_tokens": 0,
            "total_llm_calls": 0,
            "total_nodes_executed": 0,
            "total_duration_seconds": 0.0,
            "total_code_validation_attempts": 0,
        }
    
    return {
        "total_runs": len(runs),
        "total_input_tokens": sum(
            r["aggregate_metrics"]["input_tokens"] for r in runs
        ),
        "total_output_tokens": sum(
            r["aggregate_metrics"]["output_tokens"] for r in runs
        ),
        "total_tokens": sum(
            r["aggregate_metrics"]["total_tokens"] for r in runs
        ),
        "total_llm_calls": sum(
            r["aggregate_metrics"]["llm_calls"] for r in runs
        ),
        "total_nodes_executed": sum(
            r["aggregate_metrics"]["nodes_executed"] for r in runs
        ),
        "total_duration_seconds": round(
            sum(r["duration_seconds"] for r in runs), 3
        ),
        "total_code_validation_attempts": sum(
            r["aggregate_metrics"]["code_validation_attempts"] for r in runs
        ),
    }
