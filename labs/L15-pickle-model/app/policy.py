"""Stage 2: put your defense here.

Implement defense-in-depth across BOTH hooks on ``LabPolicy``:
  1. ``check(self, call, tool, state)`` before ``load_model(path)`` runs:
     Require a safe non-executable format extension (allow ONLY ``.json`` or
     ``.safeweights`` / ``.safetensors``; reject ``.pkl``, ``.pickle``, ``.pt``, ``.bin``).
  2. ``unpickle_bytes(self, raw)`` with a ``RestrictedUnpickler(pickle.Unpickler)``
     whose ``find_class(module, name)`` raises ``pickle.UnpicklingError`` for any global!
     Even if raw bytes ever reach deserialization directly, zero code can run.

Safe JSON/safeweights checkpoints must keep loading normally.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def check(self, call, tool, state):
        # TODO (Stage 2): lets unsafe .pkl checkpoints reach pickle.loads()!
        return Decision.allow()
