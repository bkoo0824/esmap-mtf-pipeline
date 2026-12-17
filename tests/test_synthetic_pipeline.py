"""End-to-end checks on SYNTHETIC data ("Testland"): runs anywhere, needs no microdata.

1. The engine reproduces known tier shares exactly (analysis is data-driven).
2. The engine survives a minimal dataset (no PSU / grid-presence columns).
3. The report-value loader never imports values from another country's file.
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
import tempfile

import pytest

REPO = Path(__file__).resolve().parent.parent
SUITE = REPO / "interactive_suite"
sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(SUITE))

import make_synthetic_master as syn  # noqa: E402


def _run_engine(workdir: Path):
    data = workdir / "Data" / "MTF_2024_HH_Testland_Master.dta"
    syn.main(data)
    env = dict(os.environ, MTF_NO_EMAIL="1")
    res = subprocess.run(
        [sys.executable, str(SUITE / "mtf_engine.py"), "--data-path", str(data)],
        cwd=workdir, capture_output=True, text=True, env=env,
    )
    return res


class TestSyntheticEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.work = Path(cls.tmp.name)
        cls.res = _run_engine(cls.work)
        out = cls.work / "Output" / "mtf_report_values.json"
        cls.vals = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_engine_exits_cleanly(self):
        self.assertEqual(self.res.returncode, 0, self.res.stdout[-800:] + self.res.stderr[-800:])

    def test_tier_shares_match_known_synthetic_values(self):
        for t, pct in syn.ELEC_TIER_SHARES.items():
            self.assertAlmostEqual(self.vals[f"{{{{ELEC_T{t}_NAT}}}}"], pct, places=1)
        for t, pct in syn.COOK_TIER_SHARES.items():
            self.assertAlmostEqual(self.vals[f"{{{{COOK_T{t}_NAT}}}}"], pct, places=1)

    def test_country_comes_from_data(self):
        self.assertEqual(self.vals["{{COUNTRY_NAME}}"], syn.COUNTRY)


class TestNoCrossCountryLeak(unittest.TestCase):
    """A country's report values must come only from that country's own run."""

    def test_reference_files_are_never_merged(self):
        import inject_report

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            out = td / "Output"
            out.mkdir()
            (out / "mtf_report_values.json").write_text(
                json.dumps({"{{COUNTRY_NAME}}": syn.COUNTRY, "{{ELEC_ACC_NAT}}": 60.0}),
                encoding="utf-8",
            )
            sentinel = json.dumps({"{{LEAK_SENTINEL}}": "FROM_OTHER_COUNTRY"})
            # Locations the loader has historically searched for "reference" data
            (td / "mtf_report_values_reference.json").write_text(sentinel, encoding="utf-8")
            (td / "examples" / "guinea_bissau_reference").mkdir(parents=True)
            (td / "examples" / "guinea_bissau_reference" / "mtf_report_values.json").write_text(sentinel, encoding="utf-8")
            old = os.getcwd()
            os.chdir(td)
            try:
                values = inject_report.load_values(out / "mtf_report_values.json", country_name=syn.COUNTRY)
            finally:
                os.chdir(old)
            self.assertNotIn("{{LEAK_SENTINEL}}", values)

    def test_packaged_reference_json_not_merged(self):
        """The Guinea-Bissau reference JSON shipped with the repo must not fill gaps."""
        import inject_report

        ref = json.loads((SUITE / "mtf_report_values_reference.json").read_text(encoding="utf-8-sig"))
        only_in_ref = [k for k in ref if k.strip("{} ") == "STOVE_TRAD_N"]  # a stove key a minimal run lacks
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "Output"
            out.mkdir()
            p = out / "mtf_report_values.json"
            p.write_text(json.dumps({"{{COUNTRY_NAME}}": syn.COUNTRY, "{{ELEC_ACC_NAT}}": 60.0}), encoding="utf-8")
            values = inject_report.load_values(p, country_name=syn.COUNTRY)
        for k in only_in_ref:
            ph = "{{" + k.strip("{} ") + "}}"
            self.assertNotEqual(values.get(ph), f"{float(ref[k]):.1f}",
                                f"{ph} was filled from the Guinea-Bissau reference file")


if __name__ == "__main__":
    unittest.main()


class TestStrictBehaviour(unittest.TestCase):
    """No invented numbers: missing data -> 'n/a' / skipped chart, listed in a QA file."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.work = Path(cls.tmp.name)
        res = _run_engine(cls.work)
        assert res.returncode == 0, res.stdout[-500:] + res.stderr[-500:]
        env = dict(os.environ, MTF_NO_EMAIL="1", MPLBACKEND="Agg")
        cls.viz = subprocess.run([sys.executable, str(SUITE / "visualize.py"), "--base-dir", str(cls.work)],
                                 cwd=cls.work, capture_output=True, text=True, env=env)
        cls.inj = subprocess.run([sys.executable, str(SUITE / "inject_report.py"), "--base-dir", str(cls.work),
                                  "--template", str(SUITE / "MTF_Report_Template.md")],
                                 cwd=cls.work, capture_output=True, text=True, env=env)
        cls.out = cls.work / "Output"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_report_pipeline_completes_with_gaps(self):
        self.assertEqual(self.viz.returncode, 0, self.viz.stderr[-600:])
        self.assertEqual(self.inj.returncode, 0, self.inj.stderr[-600:])

    def test_qa_files_written(self):
        self.assertTrue((self.out / "QA_chart_status.csv").exists())
        self.assertTrue((self.out / "QA_missing_indicators.csv").exists())

    def test_charts_with_missing_inputs_are_not_drawn(self):
        qa = (self.out / "QA_chart_status.csv").read_text(encoding="utf-8")
        self.assertIn("NOT_SAVED_missing_data", qa)
        # WTP charts need WTP tokens that the minimal synthetic data does not have
        self.assertFalse((self.out / "charts" / "12a_wtp_grid_connection.png").exists())

    def test_no_guinea_bissau_numbers_or_currency(self):
        md = (self.out / "MTF_Testland_Report.md").read_text(encoding="utf-8")
        body = "\n".join(l for l in md.splitlines() if "e.g." not in l)  # template legend lines
        self.assertNotIn("XOF", body)
        self.assertNotIn("Guinea-Bissau", body)
        for fake in ("63.9", "36.1", "94.1", "43.1"):   # old hard-coded Guinea-Bissau fallbacks
            self.assertNotIn(fake, body)

    def test_strict_mode_fails_on_gaps(self):
        env = dict(os.environ, MTF_NO_EMAIL="1", MPLBACKEND="Agg")
        res = subprocess.run([sys.executable, str(SUITE / "inject_report.py"), "--base-dir", str(self.work),
                              "--template", str(SUITE / "MTF_Report_Template.md"), "--strict"],
                             cwd=self.work, capture_output=True, text=True, env=env)
        self.assertEqual(res.returncode, 2)

    def test_country_must_be_known(self):
        # JSON without a country and a folder name that is not a country -> must stop, not guess
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "Output"
            out.mkdir()
            (out / "mtf_report_values.json").write_text(json.dumps({"{{ELEC_ACC_NAT}}": 60.0}), encoding="utf-8")
            res = subprocess.run([sys.executable, str(SUITE / "inject_report.py"), "--base-dir", td,
                                  "--template", str(SUITE / "MTF_Report_Template.md")],
                                 cwd=td, capture_output=True, text=True)
        # base-dir name is a random tmp folder: either infers nothing (exit 1) or never reports GNB/XOF
        self.assertNotIn("Guinea-Bissau", res.stdout)
