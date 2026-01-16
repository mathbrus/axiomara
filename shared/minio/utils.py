import os
import tempfile

from shared.logging.config import (
    OBJECT_STORE_TRIAL_LOGS_FILE_PATH,
    OBJECT_STORE_TRIAL_TRACEBACK_FILE_PATH,
    OBJECT_STORE_AGENT_LOGS_FILE_PATH,
)
from shared.minio.operations import download_file

OBJECT_STORE_STRATEGIES_DIR = os.environ["OBJECT_STORE_STRATEGIES_DIR"]


def read_strategy_from_object_store_as_text(
    strategy_name: str,
    version: str,
) -> str:
    """Read a strategy file found in the object store and return the code as text.

    Args:
    ----
        strategy_name: The name of the strategy
        version: The version of the strategy

    Returns:
    -------
        The code as text

    """
    strategy_path = (
        f"{OBJECT_STORE_STRATEGIES_DIR}/{strategy_name}/{version}/implementation.py"
    )
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=True) as temp_file:
        download_file(strategy_path, temp_file.name)
        with open(temp_file.name, "r") as file:
            return file.read()


def read_local_strategy_as_text(strategy_path: str) -> str:
    """Read a strategy file found in the local filesystem and return the code as text.

    Args:
    ----
        strategy_path: The path to the strategy file

    Returns:
    -------
        The code as text

    Raises:
    ------
        FileNotFoundError: If the strategy file doesn't exist

    """
    implementation_path = os.path.join(strategy_path, "implementation.py")
    if not os.path.exists(implementation_path):
        raise FileNotFoundError(f"Strategy file not found at {implementation_path}")

    with open(implementation_path, "r") as file:
        return file.read()


def read_trial_logs_from_object_store(trial_id: str) -> str:
    """Read trial logs from the object store.

    Args:
    ----
        trial_id: The unique identifier of the trial.

    Returns:
    -------
        The trial logs.

    """
    logs_file_path = OBJECT_STORE_TRIAL_LOGS_FILE_PATH.format(trial_id=trial_id)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=True) as temp_file:
        download_file(logs_file_path, temp_file.name)
        with open(temp_file.name, "r") as file:
            return file.read()


def read_trial_traceback_from_object_store(trial_id: str) -> str:
    """Read trial traceback from the object store.

    Args:
    ----
        trial_id: The unique identifier of the trial.

    Returns:
    -------
        The trial traceback.

    """
    traceback_file_path = OBJECT_STORE_TRIAL_TRACEBACK_FILE_PATH.format(
        trial_id=trial_id
    )

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=True) as temp_file:
        download_file(traceback_file_path, temp_file.name)
        with open(temp_file.name, "r") as file:
            return file.read()


def read_agent_logs_from_object_store(session_id: str) -> str:
    """Read agent logs from the object store.
    
    Args:
    ----
        session_id: The unique identifier of the agent session.
    
    Returns:
    -------
        The agent logs.
    """
    logs_file_path = OBJECT_STORE_AGENT_LOGS_FILE_PATH.format(session_id=session_id)
    
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=True) as temp_file:
        download_file(logs_file_path, temp_file.name)
        with open(temp_file.name, "r") as file:
            return file.read()
