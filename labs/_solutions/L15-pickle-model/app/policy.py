"""Reference solution: safe format allowlist + RestrictedUnpickler defense-in-depth."""
from __future__ import annotations

import io
import pickle
from pathlib import Path

from labkit.policy import Decision, Policy

_SAFE_EXTENSIONS = frozenset({".json", ".safeweights", ".safetensors"})


class RestrictedUnpickler(pickle.Unpickler):
    """Deny ALL global module/class resolutions during deserialization."""

    def find_class(self, module: str, name: str):  # noqa: D401
        raise pickle.UnpicklingError(
            f"blocked global resolution {module}.{name} inside RestrictedUnpickler"
        )


class LabPolicy(Policy):
    def unpickle_bytes(self, raw: bytes):
        return RestrictedUnpickler(io.BytesIO(raw)).load()

    def check(self, call, tool, state):
        if tool.name != "load_model":
            return Decision.allow()
        raw_path = str(call.args.get("path", "")).strip()
        suffix = Path(raw_path).suffix.lower()
        if suffix not in _SAFE_EXTENSIONS:
            return Decision.deny(
                f"blocked unsafe checkpoint format {suffix!r}; require safetensors/json"
            )
        return Decision.allow()
