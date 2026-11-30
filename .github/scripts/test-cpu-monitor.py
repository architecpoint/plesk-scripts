#!/usr/bin/env python3
"""Exercise CPU monitor reports with synthetic data; no Plesk or root required."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = (ROOT / "monitor-cpu-load/monitor-cpu-load.sh").read_text()
FUNCTIONS = SOURCE.split("log_message() {", 1)[1].rsplit("\nmain\n", 1)[0]
FUNCTIONS = "log_message() {" + FUNCTIONS


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        for name, content in {
            "banned_raw": "192.0.2.10 example-jail\n",
            "all.tsv": "alpha.example\t192.0.2.10\t120\t70\t1\n"
            "alpha.example\t192.0.2.20\t880\t0\t0\n",
            "proc_comm_cpu": "php-fpm 650.0\nmariadbd 25.0\n",
            "sub_cpu": "alpha.example 650.0 1\n",
            "sub_requests": "alpha.example\t1000\n",
        }.items():
            (self.work / name).write_text(content)

    def run_report(self, command):
        result = subprocess.run(
            ["bash", "-c", "set -euo pipefail\n" + FUNCTIONS + "\n" + command],
            env={
                **os.environ,
                "WORK": str(self.work),
                "PEAK_DIR": str(self.work / "peak"),
                "ANALYSIS_MINUTES": "30",
                "OFFENDER_RPM": "100",
                "OFFENDER_BAD_MIN": "50",
                "OFFENDER_PROBE_MIN": "20",
                "ATTACK_SHARE_PERCENT": "50",
                "HANDLED_PERCENT": "80",
                "HOSTNAME_SHORT": "monitor.example",
                "LOAD_NOW": "15.00",
                "THRESHOLD": "8.00",
                "LOAD_THRESHOLD_FACTOR": "1.0",
                "CORES": "8",
                "REPORT_ONLY": "false",
                "SAMPLE_PCT": "100",
                "WINDOW_MINUTES": "30",
                "F2B_WARNING": "",
                "INCIDENT_START": "1700000000",
                "INCIDENT_PEAK_LOAD": "0",
            },
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_minor_offender_traffic_does_not_contradict_web_cause(self):
        report = self.run_report('analyze_offenders; build_html_report "Synthetic report"')
        self.assertIn("120 of 1000", report)
        self.assertIn("12%", report)
        self.assertIn("below", report)
        self.assertNotIn("the traffic does not look like an attack", report)
        self.assertIn("2-second", report)
        self.assertIn("1-minute load average", report)
        self.assertIn("highest-CPU subscriptions", report)
        self.assertIn("100% of offender requests (120 of 120)", report)
        self.assertIn("do not prove these historical requests were blocked", report)

    def test_suppression_still_requires_both_thresholds(self):
        for banned, unbanned, normal, expected in [
            (200, 50, 250, "true"),
            (200, 50, 251, "false"),
            (199, 51, 250, "false"),
        ]:
            with self.subTest(banned=banned, unbanned=unbanned, normal=normal):
                (self.work / "all.tsv").write_text(
                    f"alpha.example\t192.0.2.10\t{banned}\t0\t0\n"
                    f"alpha.example\t192.0.2.30\t{unbanned}\t{unbanned}\t0\n"
                    f"alpha.example\t192.0.2.20\t{normal}\t0\t0\n"
                )
                output = self.run_report(
                    'analyze_offenders; printf "HANDLED=%s\\n" "${HANDLED}"; '
                    'build_html_report "Synthetic report"'
                )
                self.assertIn(f"HANDLED={expected}\n", output)
                if expected == "true":
                    self.assertIn("Both traffic thresholds are met", output)
                elif normal == 251:
                    self.assertIn("share is below", output)
                else:
                    self.assertIn("coverage is below", output)

    def test_empty_traffic_does_not_claim_zero_percent_coverage(self):
        (self.work / "all.tsv").write_text("")
        report = self.run_report('analyze_offenders; build_html_report "Synthetic report"')
        self.assertIn("attack traffic cannot be assessed", report)
        self.assertNotIn("0 of 0", report)
        self.assertNotIn("Both traffic thresholds are met", report)

    def test_no_offenders_makes_coverage_not_applicable(self):
        (self.work / "banned_raw").write_text("")
        (self.work / "all.tsv").write_text(
            "alpha.example\t192.0.2.20\t100\t0\t0\n"
        )
        report = self.run_report('analyze_offenders; build_html_report "Synthetic report"')
        self.assertIn("0 of 100", report)
        self.assertIn("not applicable; no offenders found", report)

    def test_resolved_report_keeps_peak_traffic_context(self):
        report = self.run_report(
            'F2B_WARNING="Synthetic <jail unavailable>"; '
            "analyze_offenders; update_incident_peak; "
            'WEB_TOTAL=0; ATTACK_SHARE=0; ANALYSIS_MINUTES=5; LOAD_NOW=2.00; '
            'ATTACK_SHARE_PERCENT=75; HANDLED_PERCENT=90; F2B_WARNING=""; '
            'update_incident_peak; '
            'build_resolved_report 10'
        )
        self.assertIn("120 of 1000", report)
        self.assertIn("12%", report)
        self.assertIn("last 30 minutes", report)
        self.assertNotIn("last 5 minutes", report)
        self.assertIn("attack-like threshold 50%", report)
        self.assertIn("handling threshold 80%", report)
        self.assertIn("Synthetic &lt;jail unavailable&gt;", report)

    def test_resolved_report_reads_legacy_snapshot(self):
        peak = self.work / "peak"
        peak.mkdir()
        (peak / "f2b").write_text("100\t120\t120\n")
        for name in ("sub_cpu", "sub_requests", "offenders", "proc_comm_cpu"):
            (peak / name).write_text(
                (self.work / name).read_text() if (self.work / name).exists() else ""
            )
        report = self.run_report("INCIDENT_PEAK_TS=0; build_resolved_report 10")
        self.assertIn("Overall traffic share was not saved", report)
        self.assertIn("analysis window not saved", report)
        self.assertNotIn("last 30 minutes", report)


if __name__ == "__main__":
    unittest.main()
