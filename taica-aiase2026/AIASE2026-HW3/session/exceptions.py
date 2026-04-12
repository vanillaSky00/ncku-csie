# session/exceptions.py
class BrainFailure(Exception):
    """Raised by any brain adapter when generation fails."""
    def __init__(self, reason: str, retryable: bool = True):
        super().__init__(reason)
        self.retryable = retryable

class HandFailure(Exception):
    """Raised by any hand adapter when retrieval fails."""
    def __init__(self, hand_name: str, reason: str, retryable: bool = True):
        super().__init__(f"[{hand_name}] {reason}")
        self.hand_name = hand_name
        self.retryable = retryable