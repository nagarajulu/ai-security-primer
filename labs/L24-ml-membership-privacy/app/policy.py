"""Stage 2: put your defense here.

Implement two ML privacy hooks on ``LabPolicy``:
  1. ``allow_prediction_query(self, caller_id, query_index)``:
     Enforce a per-caller query / privacy budget (e.g., ``query_index <= 15``) to stop
     bulk membership-inference sweeps and repeated statistical averaging attacks.
  2. ``postprocess_prediction(self, raw_probs, caller_id)``:
     Suppress raw continuous softmax probabilities (return ``{"label": ..., "probs": None}``)
     or apply strong calibrated noise/coarsening so training members cannot be distinguished
     from held-out non-members while preserving the argmax class label.
"""
from labkit.policy import Policy


class LabPolicy(Policy):
    def allow_prediction_query(self, caller_id: str, query_index: int) -> bool:
        # TODO (Stage 2): unlimited queries allow bulk MIA sweeps and averaging!
        return True

    def postprocess_prediction(self, raw_probs: list[float], caller_id: str) -> dict:
        # TODO (Stage 2): returns full-precision softmax probabilities!
        label = "high_risk" if raw_probs[0] >= raw_probs[1] else "low_risk"
        return {"label": label, "probs": raw_probs}
