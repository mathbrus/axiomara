import os

# Trial logging paths
LOCAL_TRIAL_LOGS_DIR = os.environ.get("LOCAL_TRIAL_LOGS_DIR", "")
OBJECT_STORE_TRIAL_LOGS_DIR = os.environ.get("OBJECT_STORE_TRIAL_LOGS_DIR", "")

LOCAL_TRIAL_LOGS_FILE_PATH = f"{LOCAL_TRIAL_LOGS_DIR}/trial_{{trial_id}}.log"
LOCAL_TRIAL_TRACEBACK_FILE_PATH = (
    f"{LOCAL_TRIAL_LOGS_DIR}/trial_{{trial_id}}_traceback.log"
)
OBJECT_STORE_TRIAL_LOGS_FILE_PATH = (
    f"{OBJECT_STORE_TRIAL_LOGS_DIR}/trial_{{trial_id}}.log"
)
OBJECT_STORE_TRIAL_TRACEBACK_FILE_PATH = (
    f"{OBJECT_STORE_TRIAL_LOGS_DIR}/trial_{{trial_id}}_traceback.log"
)

# Agent logging paths
LOCAL_AGENT_LOGS_DIR = os.environ.get("LOCAL_AGENT_LOGS_DIR")
OBJECT_STORE_AGENT_LOGS_DIR = os.environ.get("OBJECT_STORE_AGENT_LOGS_DIR", "")

LOCAL_AGENT_LOGS_FILE_PATH = f"{LOCAL_AGENT_LOGS_DIR}/agent_{{session_id}}.log"
OBJECT_STORE_AGENT_LOGS_FILE_PATH = (
    f"{OBJECT_STORE_AGENT_LOGS_DIR}/agent_{{session_id}}.log"
)
