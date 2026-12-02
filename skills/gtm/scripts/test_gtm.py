"""Tests for gtm.py. Run: python3 -m unittest discover -s ~/.claude/skills/gtm/scripts -v"""
from __future__ import annotations

import contextlib
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import gtm  # noqa: E402

SCRIPT = Path(__file__).parent / "gtm.py"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        gtm.CONFIG_PATH = self.root / "config.json"
        self.company = self.root / "Acme"
        self.company.mkdir()
        self.cli("init", str(self.company), "--name", "acme")
        self.gtm_dir = self.company / "gtm"

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            gtm.main(["--profile", "acme", *argv] if argv[0] != "init" else list(argv))
        return buf.getvalue()

    def state(self):
        return gtm.State(self.gtm_dir)


class TestProfiles(Base):
    def test_init_creates_profile_and_registers_default(self):
        self.assertTrue((self.gtm_dir / "profile.md").exists())
        cfg = json.loads(gtm.CONFIG_PATH.read_text())
        self.assertEqual(cfg["default_profile"], "acme")
        self.assertEqual(Path(cfg["profiles"]["acme"]), self.gtm_dir)

    def test_resolution_prefers_nearest_folder_over_default(self):
        other = self.root / "Client" / "deep" / "dir"
        other.mkdir(parents=True)
        (self.root / "Client" / "gtm").mkdir()
        (self.root / "Client" / "gtm" / "profile.md").write_text("# client")
        self.assertEqual(gtm.resolve_gtm_dir(None, cwd=other), self.root / "Client" / "gtm")
        self.assertEqual(gtm.resolve_gtm_dir(None, cwd=self.root), self.gtm_dir)

    def test_explicit_path_to_company_folder(self):
        self.assertEqual(gtm.resolve_gtm_dir(str(self.company)), self.gtm_dir)


class TestScoring(Base):
    def test_signal_decays_by_half_life(self):
        st = self.state()
        now = gtm.now_utc()
        self.cli("account", "upsert", "--domain", "https://www.Foo.com/about", "--fit", "80")
        self.cli("signal", "add", "--account", "foo.com", "--type", "site_visit",
                 "--ts", gtm.iso(now - timedelta(days=10)))
        intent, _ = st.intent("foo.com", now)
        self.assertAlmostEqual(intent, 6.0, delta=0.1)  # 12 points, half life 10 days

    def test_hot_requires_fit_and_intent(self):
        self.cli("account", "upsert", "--domain", "hot.com", "--fit", "85")
        self.cli("account", "upsert", "--domain", "lowfit.com", "--fit", "30")
        for d in ("hot.com", "lowfit.com"):
            self.cli("signal", "add", "--account", d, "--type", "inbound")
            self.cli("signal", "add", "--account", d, "--type", "repeat_site_visit")
        segs = {r["domain"]: r["segment"] for r in self.state().score_all(gtm.now_utc())}
        self.assertEqual(segs["hot.com"], "hot")
        self.assertEqual(segs["lowfit.com"], "cold")

    def test_dnc_and_open_deal_never_route_to_outbound(self):
        self.cli("account", "upsert", "--domain", "dnc.com", "--fit", "95", "--status", "dnc")
        self.cli("account", "upsert", "--domain", "deal.com", "--fit", "95", "--status", "open_deal")
        for d in ("dnc.com", "deal.com"):
            self.cli("signal", "add", "--account", d, "--type", "inbound")
        rows = {r["domain"]: r for r in self.state().score_all(gtm.now_utc())}
        self.assertEqual(rows["dnc.com"]["segment"], "excluded")
        self.assertEqual(rows["deal.com"]["segment"], "in_deal")
        self.assertFalse(any("SO5" in p for p in rows["deal.com"]["next_plays"]))

    def test_negative_reply_floors_at_zero(self):
        self.cli("account", "upsert", "--domain", "no.com", "--fit", "90")
        self.cli("signal", "add", "--account", "no.com", "--type", "site_visit")
        self.cli("signal", "add", "--account", "no.com", "--type", "negative_reply")
        intent, _ = self.state().intent("no.com", gtm.now_utc())
        self.assertEqual(intent, 0.0)

    def test_settings_override_thresholds(self):
        (self.gtm_dir / "settings.json").write_text(json.dumps({"thresholds": {"intent_hot": 10}}))
        self.cli("account", "upsert", "--domain", "a.com", "--fit", "75")
        self.cli("signal", "add", "--account", "a.com", "--type", "site_visit")
        rows = self.state().score_all(gtm.now_utc())
        self.assertEqual(rows[0]["segment"], "hot")

    def test_unknown_signal_rejected(self):
        with self.assertRaises(SystemExit):
            self.cli("signal", "add", "--account", "x.com", "--type", "vibes")

    def test_audience_export_only_high_fit(self):
        self.cli("account", "upsert", "--domain", "big.com", "--name", "Big Co", "--fit", "80", "--market", "US")
        self.cli("account", "upsert", "--domain", "small.com", "--fit", "50")
        out = self.root / "aud.csv"
        self.cli("audience", "--out", str(out))
        rows = list(csv.reader(open(out)))
        self.assertEqual(rows[0][0], "companyname")
        self.assertEqual([r[2] for r in rows[1:]], ["big.com"])


class TestHandoffsAndScorecard(Base):
    def test_handoff_lifecycle(self):
        out = self.cli("handoff", "add", "--from", "gtm-founder-content", "--to", "gtm-signal-outbound",
                       "--kind", "engager", "--account", "lead.com", "--summary", "CEO commented twice")
        hid = json.loads(out)["id"]
        self.assertIn(hid, self.cli("handoff", "list", "--to", "gtm-signal-outbound"))
        self.cli("handoff", "set", hid, "--status", "done", "--note", "enrolled")
        self.assertEqual(self.state().handoffs()[hid]["status"], "done")
        self.assertNotIn(hid, self.cli("handoff", "list", "--to", "gtm-signal-outbound"))

    def test_handoff_rejects_unknown_agent(self):
        with self.assertRaises(SystemExit):
            self.cli("handoff", "add", "--from", "gtm-x", "--to", "gtm-revops", "--kind", "k", "--summary", "s")

    def test_scorecard_maturity(self):
        self.cli("scorecard", "set", "AV1", "3", "--evidence", "x")
        self.cli("scorecard", "set", "av2", "3", "--evidence", "y")
        sc = self.state().scorecard()
        self.assertEqual(gtm.maturity(sc, "AV"), 40)
        self.assertEqual(gtm.maturity(sc), 8)
        self.cli("scorecard", "set", "AV1", "1", "--evidence", "regressed")
        self.assertEqual(self.state().scorecard()["AV1"]["level"], 1)

    def test_all_25_plays_present(self):
        self.assertEqual(len(gtm.PLAYS), 25)
        for k in gtm.PILLARS:
            self.assertEqual(sum(1 for p in gtm.PLAYS if p.startswith(k)), 5)


class TestImportAndLint(Base):
    def test_import_csv(self):
        f = self.root / "acc.csv"
        f.write_text("Domain,Name,Fit,Status,Market\nhttps://www.one.com,One,80,,US\n,NoDomain,50,,\ntwo.com,Two,,dnc,CA\n")
        out = json.loads(self.cli("import", str(f)))
        self.assertEqual(out, {"imported": 2, "skipped_no_domain": 1})
        acc = self.state().accounts()
        self.assertEqual(acc["one.com"]["fit"], 80)
        self.assertEqual(acc["two.com"]["status"], "dnc")

    def test_lint_masks_urls_and_flags_dashes(self):
        rules = {"banned_chars": ["-", "—"], "banned_phrases": ["delve"]}
        text = "See https://x.com/a-b-c and founder@my-site.com\nA follow-up note\nNo dashes here\nLet us delve"
        issues = gtm.lint_text(text, rules)
        self.assertEqual(sorted({i["line"] for i in issues}), [2, 4])

    def test_lint_checks_only_copy_blocks_when_present(self):
        text = "# Touch pack 2026-10-08\n- internal note\n```copy\nHi Sam, quick question\n```\n```copy\nA follow-up line\n```\n"
        issues = gtm.lint_file_text(text, {"banned_chars": ["-"]})
        self.assertEqual([i["line"] for i in issues], [7])

    def test_score_is_read_only_without_save(self):
        self.cli("account", "upsert", "--domain", "a.com", "--fit", "80")
        self.cli("score")
        self.assertFalse((self.gtm_dir / "state" / "scores.json").exists())
        self.cli("score", "--save")
        self.assertTrue((self.gtm_dir / "state" / "scores.json").exists())

    def test_audience_excludes_in_deal_by_default(self):
        self.cli("account", "upsert", "--domain", "deal.com", "--fit", "90", "--status", "open_deal")
        out = self.root / "a.csv"
        self.cli("audience", "--out", str(out))
        self.assertEqual(len(list(csv.reader(open(out)))), 1)

    def test_lint_exit_code(self):
        (self.gtm_dir / "settings.json").write_text(json.dumps({"copy_rules": {"banned_chars": ["-"]}}))
        good, bad = self.root / "good.txt", self.root / "bad.txt"
        good.write_text("clean copy")
        bad.write_text("follow-up")
        self.cli("lint", str(good))
        with self.assertRaises(SystemExit):
            self.cli("lint", str(bad))


class TestConcurrency(Base):
    def test_parallel_appends_do_not_corrupt(self):
        env = {**os.environ, "GTM_CONFIG": str(gtm.CONFIG_PATH)}
        procs = [subprocess.Popen([sys.executable, str(SCRIPT), "--profile", "acme", "signal", "add",
                                   "--account", f"c{i % 3}.com", "--type", "site_visit"],
                                  env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                 for i in range(24)]
        for p in procs:
            self.assertEqual(p.wait(), 0, p.stderr.read())
        lines = (self.gtm_dir / "state" / "signals.jsonl").read_text().splitlines()
        self.assertEqual(len(lines), 24)
        for line in lines:
            json.loads(line)


if __name__ == "__main__":
    unittest.main()
