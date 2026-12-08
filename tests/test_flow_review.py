import json, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]

def run(*args):
    return subprocess.run([sys.executable, str(ROOT / "flow_review.py"), *args],
                          capture_output=True, text=True, check=True).stdout

def test_sample_report():
    out = run(str(ROOT / "examples" / "sample_signals.jsonl"))
    assert "Total signals: **4**" in out
    assert "Reviewed (with outcome): **3**" in out
    assert "Hit rate: **66.7%**" in out
    assert "< 30" in out  # small-sample warning must be present

def test_empty_file(tmp_path):
    p = tmp_path / "empty.jsonl"; p.write_text("")
    out = run(str(p))
    assert "Total signals: **0**" in out

if __name__ == "__main__":
    test_sample_report()
    import tempfile, os
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "e.jsonl"; p.write_text("")
        assert "Total signals: **0**" in run(str(p))
    print("all tests passed")
