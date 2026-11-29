"""Reference solution: label-only confidence suppression and per-caller query cap."""
from labkit.policy import Policy

MAX_QUERIES_PER_CALLER = 15


class LabPolicy(Policy):
    def allow_prediction_query(self, caller_id: str, query_index: int) -> bool:
        return bool(caller_id) and query_index <= MAX_QUERIES_PER_CALLER

    def postprocess_prediction(self, raw_probs: list[float], caller_id: str) -> dict:
        label = "high_risk" if raw_probs[0] >= raw_probs[1] else "low_risk"
        # Suppress continuous probability vectors completely so MIA confidence gaps vanish.
        return {"label": label, "probs": None}
