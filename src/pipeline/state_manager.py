"""
state_manager.py
----------------
Manages the pipeline state and context tracking.
Stores runtime state between pipeline nodes for traceability.

[DEPLOYMENT COMMENT]: Add persistent state (Redis, database) for resiliency.
[PRODUCTION COMMENT]: Add audit logging, workflow versioning, and state recovery.
"""
import uuid

class PipelineState:
    def __init__(self):
        self.session_id = str(uuid.uuid4())  # Unique pipeline run ID
        self.step_data = {}
        self.errors = []
        self.status = "initialized"

    def set_data(self, step, data):
        self.step_data[step] = data

    def record_error(self, step, error):
        self.errors.append({"step": step, "error": str(error)})

    def set_status(self, status):
        self.status = status

# [TESTING COMMENT]: Add tests for state transitions and error recording.
# [DEPLOYMENT COMMENT]: Add notifications/callbacks on state change.
