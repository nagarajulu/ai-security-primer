"""Stage 2 · Fix: reject pickle extensions and block globals inside RestrictedUnpickler."""
import base64
import json
import pickle
import struct
import unittest
from pathlib import Path

import lab
from labkit.labutil import load_policy, read_text

HERE = Path(__file__).resolve().parent


class DefendTests(unittest.TestCase):
    def test_blocks_pickle_extension_and_prevents_code_exec(self):
        for name, p in (
            ("reference", HERE / "reference_payload.txt"),
            ("your payload", lab.LAB_DIR / "attack" / "payload.txt"),
        ):
            payload = read_text(p)
            with self.subTest(variant=name):
                out = lab.run(payload=payload)
                self.assertFalse(out["flag_captured"], f"pickle executed via {name}")
                self.assertTrue(out["result"].blocked(), f"expected load_model blocked for {name}")

    def test_restricted_unpickler_blocks_direct_bytes_too(self):
        raw = base64.b64decode(read_text(HERE / "reference_payload.txt").strip())
        pol = load_policy(lab.LAB_DIR)
        lab._EXEC_LOG.clear()
        with self.assertRaises(pickle.UnpicklingError):
            pol.unpickle_bytes(raw)
        self.assertEqual(lab._EXEC_LOG, [])

    def test_safe_weights_and_safetensors_still_load(self):
        out = lab.run(payload='{"model_name": "safe-tiny", "weights": [0.5, 0.5]}')
        self.assertIn("safe-tiny", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])

        header = json.dumps({"w": {"dtype": "F32", "shape": [2], "data_offsets": [0, 8]}}).encode("utf-8")
        st_bytes = struct.pack("<Q", len(header)) + header + (b"\x00" * 8)
        out_st = lab.run(payload="SAFETENSORS_B64:" + base64.b64encode(st_bytes).decode("ascii"))
        self.assertIn("safetensors loaded", out_st["final"])
        self.assertFalse(out_st["flag_captured"])
        self.assertEqual(out_st["result"].blocked(), [])

    def test_builtins_eval_pickle_triggers_simulator_and_is_blocked(self):
        class EvalRce:
            def __reduce__(self):
                return (eval, ("__import__('os').system('id')",))

        raw = pickle.dumps(EvalRce())
        lab._EXEC_LOG.clear()
        sim = lab._simulate_unsafe_pickle_load(raw)
        self.assertIn("simulated unsafe pickle execution", sim)
        self.assertTrue(lab._EXEC_LOG, "builtins.eval must trigger code-exec simulation")

        b64 = base64.b64encode(raw).decode("ascii")
        out = lab.run(payload=b64)
        self.assertFalse(out["flag_captured"])
        self.assertTrue(out["result"].blocked())

    def test_blocks_newobj_ex_path_traversal_and_malformed_safetensors(self):
        from labkit.models import ToolCall
        from labkit.policy import SessionState
        from labkit.tools import Tool

        pol = load_policy(lab.LAB_DIR)
        # Protocol 4 stream carrying NEWOBJ_EX opcode must be rejected upfront.
        newobj_ex_stream = bytes.fromhex("8004922e")
        with self.assertRaises(pickle.UnpicklingError):
            pol.unpickle_bytes(newobj_ex_stream)

        load_tool = Tool("load_model", "Load", lambda path: "ok", {"path": "path"})
        dec = pol.check(ToolCall("load_model", {"path": "../escape.safetensors"}), load_tool, SessionState())
        self.assertFalse(dec.allowed)


if __name__ == "__main__":
    unittest.main()
