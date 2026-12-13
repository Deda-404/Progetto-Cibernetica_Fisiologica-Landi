"""Check reproducibility of two independent M15–M16 runs and legacy archives."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from analysis.control_robustness import CASES
from analysis.sensitivity import PROTOCOLS
from cibernetica.control import HORIZON
from identification.objective import ROOT


def compare(first: object, second: object) -> None:
    """Compare numerical JSON recursively, preserving keys and array lengths."""
    if isinstance(first, dict):
        if not isinstance(second, dict) or first.keys() != second.keys():
            raise ValueError("JSON key mismatch")
        for key, value in first.items():
            compare(value, second[key])
    elif isinstance(first, list):
        if not isinstance(second, list):
            raise ValueError("Expected list")
        for a, b in zip(first, second, strict=True):
            compare(a, b)
    elif isinstance(first, (float, int)):
        np.testing.assert_allclose(first, second, rtol=1e-7, atol=1e-7, equal_nan=False)
    elif first != second:
        raise ValueError("JSON field mismatch")


def audit(first: Path, second: Path) -> None:
    """Fail loudly for missing scenarios, solver errors or numerical differences."""
    for line in (first / "m15/baseline.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        if hashlib.sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(name)
    for name in ("local.json", "metrics.csv", "traces.csv"):
        milestone = "m15" if name.endswith("json") else "m16"
        a, b = first / milestone / name, second / ("control-" + milestone) / name
        print(name, "byte equality:", a.read_bytes() == b.read_bytes())
        if milestone == "m15":
            compare(json.loads(a.read_text()), json.loads(b.read_text()))
            continue
        # An empty diagnostics column means no failures, not missing measurements.
        types = {"failures": "string"} if name == "metrics.csv" else {}
        x, y = pd.read_csv(a, dtype=types), pd.read_csv(b, dtype=types)
        pd.testing.assert_frame_equal(x, y, check_exact=False, rtol=1e-7, atol=1e-7)
        if not np.isfinite(x.select_dtypes("number")).all().all():
            raise ValueError("Missing or non-finite numeric entry")
        if name == "traces.csv":
            np.testing.assert_allclose(x.u, y.u, atol=1e-8, rtol=0)
            for _, group in x.groupby(["protocol", "policy"]):
                np.testing.assert_array_equal(group.week, np.arange(HORIZON+1))
            if len(x) != 2 * 11 * (HORIZON+1):
                raise ValueError("Incomplete nominal trajectories")
        else:
            if (x.violations.sum() or x.rejected.sum() or (x.success != x.solves).any()
                    or x.failures.notna().any() or x.solves.sum() != 90):
                raise ValueError("Simulation or optimization failure")
            if x.duplicated(["protocol", "case", "policy"]).any():
                raise ValueError("Duplicate policy")
            for protocol in PROTOCOLS:
                for case in CASES:
                    frame = x[(x.protocol == protocol) & (x.case == case)].set_index("policy")
                    if len(frame) != (11 if case == "nominal" else 5) or frame.start_kg.nunique() != 1:
                        raise ValueError("Incomplete or unpaired experiment")
                    if case == "nominal":
                        pair = frame.loc[["Flat", "R12"]]
                        np.testing.assert_allclose(pair.sum_u, 6, rtol=0, atol=1e-10)
                        print(protocol, "relative AUC difference:", abs(pair.auc.iloc[1]/pair.auc.iloc[0]-1))
    print("Replay checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=Path, default=ROOT / "results")
    parser.add_argument("--second", type=Path, default=ROOT / "build")
    options = parser.parse_args()
    audit(options.first, options.second)
