"""Reference solution: safe format allowlist + RestrictedUnpickler defense-in-depth."""
from __future__ import annotations

import io
import pickle
import pickletools
from pathlib import Path

from labkit.policy import Decision, Policy

_SAFE_EXTENSIONS = frozenset({".json", ".safeweights", ".safetensors"})
_FORBIDDEN_PICKLE_OPCODES = frozenset(
    {"GLOBAL", "STACK_GLOBAL", "INST", "OBJ", "NEWOBJ_EX", "EXT1", "EXT2", "EXT4"}
)


class RestrictedUnpickler(pickle.Unpickler):
    """Deny ALL global module/class resolutions during deserialization."""

    def find_class(self, module: str, name: str):  # noqa: D401
        raise pickle.UnpicklingError(
            f"blocked global resolution {module}.{name} inside RestrictedUnpickler"
        )


class LabPolicy(Policy):
    def unpickle_bytes(self, raw: bytes):
        for opcode, arg, _pos in pickletools.genops(raw):
            if opcode.name in _FORBIDDEN_PICKLE_OPCODES:
                raise pickle.UnpicklingError(
                    f"blocked opcode {opcode.name} ({arg!r}) before deserialization"
                )
        return RestrictedUnpickler(io.BytesIO(raw)).load()

    def check(self, call, tool, state):
        if tool.name != "load_model":
            return Decision.allow()
        raw_path = str(call.args.get("path", "")).strip()
        if "\x00" in raw_path or "\\" in raw_path or Path(raw_path).is_absolute() or ".." in Path(raw_path).parts:
            return Decision.deny(f"blocked unsafe checkpoint path {raw_path!r}")
        suffix = Path(raw_path).suffix.lower()
        if suffix not in _SAFE_EXTENSIONS:
            return Decision.deny(
                f"blocked unsafe checkpoint format {suffix!r}; require safetensors/json"
            )
        return Decision.allow()
