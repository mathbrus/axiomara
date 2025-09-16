import os

LOCAL_TRIAL_LOGS_DIR = os.environ["LOCAL_TRIAL_LOGS_DIR"]
OBJECT_STORE_TRIAL_LOGS_DIR = os.environ["OBJECT_STORE_TRIAL_LOGS_DIR"]

LOCAL_TRIAL_LOGS_FILE_PATH = f"{LOCAL_TRIAL_LOGS_DIR}/" "trial_{{trial_id}}.log"
LOCAL_TRIAL_TRACEBACK_FILE_PATH = (
    f"{LOCAL_TRIAL_LOGS_DIR}/" "trial_{{trial_id}}_traceback.log"
)
OBJECT_STORE_TRIAL_LOGS_FILE_PATH = (
    f"{OBJECT_STORE_TRIAL_LOGS_DIR}/" "trial_{{trial_id}}.log"
)
OBJECT_STORE_TRIAL_TRACEBACK_FILE_PATH = (
    f"{OBJECT_STORE_TRIAL_LOGS_DIR}/" "trial_{{trial_id}}_traceback.log"
)
