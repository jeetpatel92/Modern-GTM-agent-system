#!/usr/bin/env python3
"""GTM state bus shared by the gtm-* agents.

One profile = one company being taken to market (your own, or a client). Each
profile lives in a `gtm/` folder holding `profile.md` (the brief every agent
reads) and `state/` (the append-only ledgers below). Agents run in parallel,
so every write is an flock'd append to a JSONL file and every read folds the
events. Nothing here talks to the network.

  state/accounts.jsonl   account upserts (fit, tier, market, status)
  state/signals.jsonl    intent signals (site visit, job change, reply...)
  state/handoffs.jsonl   work passed between agents
  state/scorecard.jsonl  0-3 maturity per play (25 plays, 5 pillars)
  state/runs.jsonl       one line per agent run
  state/scores.json      last `score` snapshot (read by humans and agents)

Stdlib only, Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import fcntl
import json
import math
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

CONFIG_PATH = Path(os.environ.get("GTM_CONFIG", Path.home() / ".claude" / "gtm" / "config.json"))
SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_DIR / "templates" / "profile.md"

PILLARS = {
    "AV": ("AI search visibility", "gtm-ai-visibility"),
    "SO": ("Signal-based outbound", "gtm-signal-outbound"),
    "FC": ("Founder and employee content", "gtm-founder-content"),
    "PA": ("Paid ads", "gtm-paid-ads"),
    "RO": ("RevOps", "gtm-revops"),
}

PLAYS = {
    "AV1": "Buyer-question pages, answer first",
    "AV2": "Best-of and comparison pages",
    "AV3": "Named author and schema on every page",
    "AV4": "Mentions on LinkedIn, Reddit, G2",
    "AV5": "Share of voice tracking",
    "SO1": "Signals: site visits, job changes",
    "SO2": "ICP, TAM list, waterfall enrichment",
    "SO3": "Verified emails and mobiles",
    "SO4": "Domains, warm-up, bounce under 2%",
    "SO5": "Email, LinkedIn, calls in sequence",
    "FC1": "Founder and employee posts",
    "FC2": "Sourced from sales calls",
    "FC3": "Founder voice, scored for quality",
    "FC4": "Comments and DMs on target accounts",
    "FC5": "Engagers enriched, routed to outbound",
    "PA1": "Scored accounts as ad audiences",
    "PA2": "Site visitors matched to accounts",
    "PA3": "Retargeting in sync, both platforms",
    "PA4": "Thought Leader Ads on founder posts",
    "PA5": "Ad engagement back to the CRM",
    "RO1": "Data foundation: one clean CRM",
    "RO2": "Signal layer: intent and engagement",
    "RO3": "Fit and intent scoring per account",
    "RO4": "Routing: the right rep, right context",
    "RO5": "Dashboards, attribution and agents",
}

LEVELS = {
    0: "not started",
    1: "manual / ad hoc",
    2: "systemised (repeatable SOP or skill)",
    3: "automated and measured",
}

# weight = points added to intent when fresh; half_life = days until it is worth half.
SIGNALS = {
    "inbound": (45, 21),            # form fill, DM, email asking for help
    "positive_reply": (40, 21),
    "meeting_booked": (50, 30),
    "pricing_page_visit": (25, 10),
    "site_visit": (12, 10),
    "repeat_site_visit": (20, 10),
    "content_engagement": (10, 14),  # liked or commented on a founder post
    "comment": (12, 14),
    "competitor_engager": (8, 21),   # engaged with a competitor or category post
    "ad_engagement": (8, 14),
    "ai_visibility_gap": (10, 45),   # we checked: they are missing from AI answers
    "job_change": (20, 60),          # a champion or buyer moved into a target account
    "new_exec": (15, 60),            # new CEO / COO / CMO hired
    "hiring_marketing": (15, 30),    # hiring SEO / content / growth roles
    "funding": (15, 45),
    "new_location": (18, 45),        # Tier A: opening a second site
    "review_drop": (10, 30),         # Tier A: rating or review velocity falling
    "tech_change": (10, 45),         # replatform, new CRM, site relaunch
    "negative_reply": (-40, 90),
    "custom": (10, 21),
}

DEFAULT_THRESHOLDS = {"fit_hot": 70, "intent_hot": 50, "fit_qualify": 40}

STATUSES = ("prospect", "open_deal", "customer", "dnc", "competitor", "partner")

SEGMENT_PLAYS = {
    "hot": ["SO5 multichannel sequence now", "FC4 founder comment or DM", "PA3 retarget", "RO4 route to founder today"],
    "nurture": ["PA1 add to ad audience", "FC4 engage their posts", "AV1 answer their buyer questions"],
    "qualify": ["research the account (sales:account-research)", "re-score fit"],
    "in_deal": ["RO4 founder follow-up, no sequences or ads unless the founder opts in"],
    "customer": ["expansion and referral asks", "case-study candidate (FC2)"],
    "excluded": ["none: do not contact"],
    "cold": ["none this week"],
}


# ---------------------------------------------------------------- utilities

def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_ts(value: str) -> datetime:
    value = value.strip()
    if len(value) == 10:
        value += "T00:00:00Z"
    value = value.replace("Z", "+00:00")
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def norm_domain(value: str) -> str:
    d = value.strip().lower()
    for prefix in ("https://", "http://"):
        if d.startswith(prefix):
            d = d[len(prefix):]
    if d.startswith("www."):
        d = d[4:]
    return d.split("/")[0]


def append(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False) + "\n"
    with open(path, "a", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.write(line)
        fh.flush()
        fcntl.flock(fh, fcntl.LOCK_UN)


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                print(f"warning: skipped corrupt line {n} in {path.name}", file=sys.stderr)
    return out


def load_config() -> dict:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text())
    return {"default_profile": None, "profiles": {}}


def save_config(cfg: dict) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2) + "\n")


# ---------------------------------------------------------------- profiles

def resolve_gtm_dir(profile: str | None = None, cwd: Path | None = None) -> Path:
    """Explicit name/path > $GTM_PROFILE > nearest gtm/profile.md above cwd > config default."""
    cfg = load_config()
    candidate = profile or os.environ.get("GTM_PROFILE")
    if candidate:
        if candidate in cfg.get("profiles", {}):
            return Path(cfg["profiles"][candidate]).expanduser()
        p = Path(candidate).expanduser()
        if p.name == "profile.md":
            p = p.parent
        if (p / "gtm" / "profile.md").exists():
            p = p / "gtm"
        return p
    here = (cwd or Path.cwd()).resolve()
    for d in [here, *here.parents]:
        if (d / "gtm" / "profile.md").exists():
            return d / "gtm"
        if d.name == "gtm" and (d / "profile.md").exists():
            return d
    default = cfg.get("default_profile")
    if default:
        return Path(cfg["profiles"].get(default, default)).expanduser()
    raise SystemExit("No GTM profile found. Run: gtm.py init <company folder> --name <slug>")


class State:
    def __init__(self, gtm_dir: Path):
        self.dir = gtm_dir
        self.state = gtm_dir / "state"
        self.settings = {}
        sp = gtm_dir / "settings.json"
        if sp.exists():
            self.settings = json.loads(sp.read_text())

    def f(self, name: str) -> Path:
        return self.state / name

    @property
    def thresholds(self) -> dict:
        return {**DEFAULT_THRESHOLDS, **self.settings.get("thresholds", {})}

    def signal_spec(self, kind: str) -> tuple[float, float]:
        override = self.settings.get("signals", {}).get(kind)
        if override:
            return float(override["weight"]), float(override["half_life"])
        return SIGNALS[kind]

    # accounts ----------------------------------------------------------
    def accounts(self) -> dict[str, dict]:
        acc: dict[str, dict] = {}
        for ev in read_jsonl(self.f("accounts.jsonl")):
            d = ev["domain"]
            merged = acc.get(d, {"domain": d, "status": "prospect"})
            merged.update({k: v for k, v in ev.items() if v is not None and k != "op"})
            acc[d] = merged
        return acc

    # signals -----------------------------------------------------------
    def intent(self, domain: str, at: datetime, signals: list[dict] | None = None) -> tuple[float, list[str]]:
        total, reasons = 0.0, []
        for s in signals if signals is not None else read_jsonl(self.f("signals.jsonl")):
            if s["account"] != domain:
                continue
            weight, half_life = self.signal_spec(s["type"])
            if s.get("weight") is not None:
                weight = float(s["weight"])
            age = max(0.0, (at - parse_ts(s["ts"])).total_seconds() / 86400)
            if age > half_life * 6:
                continue
            pts = weight * math.pow(0.5, age / half_life)
            total += pts
            reasons.append(f"{s['type']}({pts:+.0f})")
        return max(0.0, min(100.0, total)), reasons

    def segment(self, acc: dict, intent: float) -> str:
        t = self.thresholds
        status = acc.get("status", "prospect")
        if status in ("dnc", "competitor"):
            return "excluded"
        if status == "customer":
            return "customer"
        if status == "open_deal":
            return "in_deal"
        fit = float(acc.get("fit") or 0)
        if fit >= t["fit_hot"] and intent >= t["intent_hot"]:
            return "hot"
        if fit >= t["fit_hot"]:
            return "nurture"
        if fit >= t["fit_qualify"] and intent >= t["intent_hot"]:
            return "qualify"
        return "cold"

    def score_all(self, at: datetime) -> list[dict]:
        signals = read_jsonl(self.f("signals.jsonl"))
        rows = []
        for d, acc in self.accounts().items():
            intent, reasons = self.intent(d, at, signals)
            seg = self.segment(acc, intent)
            fit = float(acc.get("fit") or 0)
            rows.append({
                "domain": d,
                "name": acc.get("name", d),
                "market": acc.get("market", ""),
                "tier": acc.get("tier", ""),
                "status": acc.get("status", "prospect"),
                "fit": round(fit),
                "intent": round(intent),
                "priority": round(fit * 0.6 + intent * 0.4),
                "segment": seg,
                "next_plays": SEGMENT_PLAYS[seg],
                "why": reasons,
            })
        order = {"hot": 0, "in_deal": 1, "qualify": 2, "nurture": 3, "customer": 4, "cold": 5, "excluded": 6}
        rows.sort(key=lambda r: (order[r["segment"]], -r["priority"]))
        return rows

    # handoffs ----------------------------------------------------------
    def handoffs(self) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for ev in read_jsonl(self.f("handoffs.jsonl")):
            if ev.get("op") == "status":
                if ev["id"] in out:
                    out[ev["id"]]["status"] = ev["status"]
                    out[ev["id"]].setdefault("history", []).append({"ts": ev["ts"], "status": ev["status"], "note": ev.get("note", "")})
            else:
                out[ev["id"]] = dict(ev)
        return out

    # scorecard ---------------------------------------------------------
    def scorecard(self) -> dict[str, dict]:
        sc = {pid: {"play": pid, "name": PLAYS[pid], "level": 0, "evidence": "not assessed", "next": "", "ts": None}
              for pid in PLAYS}
        for ev in read_jsonl(self.f("scorecard.jsonl")):
            sc[ev["play"]].update({k: ev[k] for k in ("level", "evidence", "next", "ts", "by") if k in ev})
        return sc


# ---------------------------------------------------------------- commands

def cmd_where(args):
    d = resolve_gtm_dir(args.profile)
    print(json.dumps({
        "gtm_dir": str(d),
        "profile": str(d / "profile.md"),
        "state_dir": str(d / "state"),
        "profile_exists": (d / "profile.md").exists(),
        "skill_dir": str(SKILL_DIR),
    }, indent=2))


def cmd_init(args):
    base = Path(args.path).expanduser().resolve()
    gtm_dir = base if base.name == "gtm" else base / "gtm"
    (gtm_dir / "state").mkdir(parents=True, exist_ok=True)
    profile = gtm_dir / "profile.md"
    created = False
    if not profile.exists():
        text = TEMPLATE.read_text() if TEMPLATE.exists() else "# GTM profile\n"
        profile.write_text(text.replace("{{COMPANY}}", args.name or base.name))
        created = True
    cfg = load_config()
    slug = args.name or base.name.lower().replace(" ", "-")
    cfg.setdefault("profiles", {})[slug] = str(gtm_dir)
    if args.default or not cfg.get("default_profile"):
        cfg["default_profile"] = slug
    save_config(cfg)
    print(json.dumps({"profile": slug, "gtm_dir": str(gtm_dir), "profile_created": created,
                      "default": cfg["default_profile"]}, indent=2))


def cmd_profiles(args):
    cfg = load_config()
    for slug, path in cfg.get("profiles", {}).items():
        mark = "*" if slug == cfg.get("default_profile") else " "
        print(f"{mark} {slug:24} {path}")


def cmd_account(args):
    st = State(resolve_gtm_dir(args.profile))
    if args.action == "upsert":
        if args.status and args.status not in STATUSES:
            raise SystemExit(f"status must be one of {STATUSES}")
        if args.fit is not None and not 0 <= args.fit <= 100:
            raise SystemExit("fit must be 0-100")
        rec = {"op": "upsert", "ts": iso(now_utc()), "domain": norm_domain(args.domain), "name": args.name,
               "market": args.market, "tier": args.tier, "fit": args.fit, "fit_notes": args.fit_notes,
               "status": args.status, "crm_id": args.crm_id, "by": args.by}
        append(st.f("accounts.jsonl"), rec)
        print(json.dumps(st.accounts()[rec["domain"]], indent=2))
    elif args.action == "show":
        d = norm_domain(args.domain)
        acc = st.accounts().get(d)
        if not acc:
            raise SystemExit(f"unknown account {d}")
        intent, why = st.intent(d, now_utc())
        sigs = [s for s in read_jsonl(st.f("signals.jsonl")) if s["account"] == d]
        print(json.dumps({**acc, "intent": round(intent), "segment": st.segment(acc, intent),
                          "why": why, "signals": sigs}, indent=2))
    elif args.action == "list":
        for d, a in sorted(st.accounts().items()):
            print(f"{d:34} fit={a.get('fit','?'):>3} {a.get('status','prospect'):10} {a.get('market','')}")


def cmd_signal(args):
    st = State(resolve_gtm_dir(args.profile))
    if args.type not in SIGNALS and args.type not in st.settings.get("signals", {}):
        raise SystemExit(f"unknown signal type {args.type}; known: {', '.join(SIGNALS)}")
    d = norm_domain(args.account)
    if d not in st.accounts():
        append(st.f("accounts.jsonl"), {"op": "upsert", "ts": iso(now_utc()), "domain": d, "name": args.name or d,
                                        "by": args.by})
    rec = {"id": uuid.uuid4().hex[:10], "ts": iso(parse_ts(args.ts) if args.ts else now_utc()), "account": d,
           "type": args.type, "source": args.source, "note": args.note, "weight": args.weight, "by": args.by}
    append(st.f("signals.jsonl"), rec)
    intent, _ = st.intent(d, now_utc())
    print(json.dumps({"logged": rec, "intent_now": round(intent)}, indent=2))


def cmd_score(args):
    st = State(resolve_gtm_dir(args.profile))
    at = parse_ts(args.now) if args.now else now_utc()
    rows = st.score_all(at)
    if args.save:
        snap = {"scored_at": iso(at), "thresholds": st.thresholds, "accounts": rows}
        st.state.mkdir(parents=True, exist_ok=True)
        st.f("scores.json").write_text(json.dumps(snap, indent=2))
    if args.segment:
        rows = [r for r in rows if r["segment"] in args.segment.split(",")]
    rows = rows[: args.top] if args.top else rows
    if args.json:
        print(json.dumps(rows, indent=2))
        return
    if not rows:
        print("no accounts scored yet")
        return
    print(f"{'segment':9} {'pri':>3} {'fit':>3} {'int':>3}  {'account':32} {'mkt':6} next")
    for r in rows:
        print(f"{r['segment']:9} {r['priority']:>3} {r['fit']:>3} {r['intent']:>3}  {r['name'][:32]:32} "
              f"{r['market'][:6]:6} {r['next_plays'][0]}")


def cmd_audience(args):
    """LinkedIn Matched Audiences company list (also usable as a Google Ads account list)."""
    st = State(resolve_gtm_dir(args.profile))
    rows = st.score_all(now_utc())
    segs = set(args.segments.split(","))
    picked = [r for r in rows if r["segment"] in segs and r["fit"] >= args.min_fit]
    accounts = st.accounts()
    out = Path(args.out) if args.out else st.dir / "audiences" / f"linkedin_companies_{now_utc():%Y%m%d}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["companyname", "companywebsite", "companyemaildomain", "companycountry"])
        for r in picked:
            w.writerow([accounts[r["domain"]].get("name", r["domain"]), f"https://{r['domain']}", r["domain"],
                        accounts[r["domain"]].get("market", "")])
    print(json.dumps({"file": str(out), "accounts": len(picked),
                      "note": "LinkedIn will not serve a matched audience below 300 matched members; check the current minimum in Campaign Manager"}, indent=2))


def cmd_handoff(args):
    st = State(resolve_gtm_dir(args.profile))
    agents = {a for _, a in PILLARS.values()} | {"gtm-conductor", "founder"}
    if args.action == "add":
        for who in (args.frm, args.to):
            if who not in agents:
                raise SystemExit(f"unknown agent {who}; use one of {sorted(agents)}")
        rec = {"id": uuid.uuid4().hex[:8], "ts": iso(now_utc()), "from": args.frm, "to": args.to, "kind": args.kind,
               "account": norm_domain(args.account) if args.account else None, "summary": args.summary,
               "payload": json.loads(args.payload) if args.payload else None, "status": "open"}
        append(st.f("handoffs.jsonl"), rec)
        print(json.dumps(rec, indent=2))
    elif args.action == "list":
        items = [h for h in st.handoffs().values()
                 if (not args.to or h["to"] == args.to) and (args.status == "all" or h["status"] == args.status)]
        if args.json:
            print(json.dumps(items, indent=2))
            return
        if not items:
            print("no handoffs")
        for h in items:
            acct = f" [{h['account']}]" if h.get("account") else ""
            print(f"{h['id']} {h['status']:7} {h['from']} -> {h['to']} {h['kind']}{acct}: {h['summary']}")
    elif args.action == "set":
        if args.id not in st.handoffs():
            raise SystemExit(f"unknown handoff {args.id}")
        append(st.f("handoffs.jsonl"), {"op": "status", "id": args.id, "status": args.status, "note": args.note,
                                        "ts": iso(now_utc())})
        print(json.dumps(st.handoffs()[args.id], indent=2))


def maturity(sc: dict[str, dict], prefix: str | None = None) -> int:
    plays = [p for p in sc.values() if not prefix or p["play"].startswith(prefix)]
    return round(100 * sum(p["level"] for p in plays) / (3 * len(plays)))


def cmd_scorecard(args):
    st = State(resolve_gtm_dir(args.profile))
    if args.action == "set":
        pid = args.play.upper()
        if pid not in PLAYS:
            raise SystemExit(f"unknown play {pid}")
        if args.level not in LEVELS:
            raise SystemExit("level must be 0-3")
        append(st.f("scorecard.jsonl"), {"play": pid, "level": args.level, "evidence": args.evidence,
                                         "next": args.next or "", "ts": iso(now_utc()), "by": args.by})
    sc = st.scorecard()
    if args.json:
        print(json.dumps({"overall": maturity(sc), "pillars": {k: maturity(sc, k) for k in PILLARS},
                          "plays": list(sc.values())}, indent=2))
        return
    if args.action == "set":
        p = sc[args.play.upper()]
        print(f"{p['play']} -> {p['level']} ({LEVELS[p['level']]})")
        return
    print(f"GTM maturity {maturity(sc)}%   (0 none, 1 manual, 2 systemised, 3 automated + measured)\n")
    for k, (title, agent) in PILLARS.items():
        print(f"{title} [{agent}]  {maturity(sc, k)}%")
        for pid in [p for p in PLAYS if p.startswith(k)]:
            p = sc[pid]
            bar = "#" * p["level"] + "." * (3 - p["level"])
            print(f"  {pid} {bar} {p['name']:40} {p['evidence'][:70]}")
        print()


def cmd_run(args):
    st = State(resolve_gtm_dir(args.profile))
    if args.action == "log":
        rec = {"ts": iso(now_utc()), "agent": args.agent, "mode": args.mode, "summary": args.summary,
               "metrics": json.loads(args.metrics) if args.metrics else None}
        append(st.f("runs.jsonl"), rec)
        print(json.dumps(rec, indent=2))
    else:
        for r in read_jsonl(st.f("runs.jsonl"))[-args.last:]:
            print(f"{r['ts']} {r['agent']:22} {r['mode']:8} {r['summary']}")


def cmd_import(args):
    """Bulk upsert accounts from a CSV with a `domain` column (CRM or list exports)."""
    st = State(resolve_gtm_dir(args.profile))
    n, skipped = 0, 0
    with open(args.file, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
            if not row.get("domain"):
                skipped += 1
                continue
            fit = row.get("fit")
            status = row.get("status") or None
            if status and status not in STATUSES:
                raise SystemExit(f"row {n + skipped + 1}: bad status {status}")
            append(st.f("accounts.jsonl"), {
                "op": "upsert", "ts": iso(now_utc()), "domain": norm_domain(row["domain"]),
                "name": row.get("name") or None, "market": row.get("market") or None,
                "tier": row.get("tier") or None, "fit": int(float(fit)) if fit else None,
                "fit_notes": row.get("fit_notes") or None, "status": status,
                "crm_id": row.get("crm_id") or None, "by": args.by})
            n += 1
    print(json.dumps({"imported": n, "skipped_no_domain": skipped}, indent=2))


URL_RE = r"(https?://\S+|www\.\S+|\S+@\S+\.\w+|\b[\w.]+\.(com|io|ai|co|org|net|in|au|nz|ca)(/\S*)?)"


def lint_text(text: str, rules: dict) -> list[dict]:
    """Copy rule check. URLs and emails are masked first, so slugs never trip the dash rule."""
    import re
    issues = []
    banned_chars = rules.get("banned_chars", [])
    banned_phrases = [p.lower() for p in rules.get("banned_phrases", [])]
    for n, line in enumerate(text.splitlines(), 1):
        masked = re.sub(URL_RE, lambda m: "U" * len(m.group(0)), line)
        for ch in banned_chars:
            col = masked.find(ch)
            if col != -1:
                issues.append({"line": n, "col": col + 1, "rule": f"banned character {ch!r}",
                               "text": line.strip()[:120]})
        low = masked.lower()
        for ph in banned_phrases:
            if ph in low:
                issues.append({"line": n, "col": low.find(ph) + 1, "rule": f"banned phrase {ph!r}",
                               "text": line.strip()[:120]})
    return issues


def copy_blocks(text: str) -> list[tuple[int, str]]:
    """Publishable copy lives in ```copy fenced blocks. Returns (first line number, block text).
    With no such blocks the whole file counts as copy."""
    lines = text.splitlines()
    blocks, inside, start, buf = [], False, 0, []
    for n, line in enumerate(lines, 1):
        stripped = line.strip()
        if not inside and stripped.startswith("```copy"):
            inside, start, buf = True, n + 1, []
        elif inside and stripped.startswith("```"):
            blocks.append((start, "\n".join(buf)))
            inside = False
        elif inside:
            buf.append(line)
    return blocks if blocks else [(1, text)]


def lint_file_text(text: str, rules: dict) -> list[dict]:
    issues = []
    for start, block in copy_blocks(text):
        for i in lint_text(block, rules):
            i["line"] += start - 1
            issues.append(i)
    return issues


def cmd_lint(args):
    st = State(resolve_gtm_dir(args.profile))
    rules = st.settings.get("copy_rules", {})
    if not rules:
        print(json.dumps({"ok": True, "note": "no copy_rules in settings.json for this profile"}))
        return
    text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
    issues = lint_file_text(text, rules)
    print(json.dumps({"ok": not issues, "checked": "copy blocks" if "```copy" in text else "whole file",
                      "issues": issues}, indent=2))
    if issues:
        raise SystemExit(1)


def cmd_status(args):
    d = resolve_gtm_dir(args.profile)
    st = State(d)
    sc = st.scorecard()
    rows = st.score_all(now_utc())
    hand = [h for h in st.handoffs().values() if h["status"] in ("open", "claimed")]
    runs = read_jsonl(st.f("runs.jsonl"))
    last = {}
    for r in runs:
        last[r["agent"]] = r["ts"]
    for ev in read_jsonl(st.f("scorecard.jsonl")):
        if ev.get("by") and ev.get("ts") and ev["ts"] > last.get(ev["by"], ""):
            last[ev["by"]] = ev["ts"]
    segs: dict[str, int] = {}
    for r in rows:
        segs[r["segment"]] = segs.get(r["segment"], 0) + 1
    data = {
        "profile": str(d),
        "maturity": {"overall": maturity(sc), **{PILLARS[k][0]: maturity(sc, k) for k in PILLARS}},
        "accounts": segs,
        "open_handoffs": {a: sum(1 for h in hand if h["to"] == a) for a in sorted({h["to"] for h in hand})},
        "last_activity": last,
        "weakest_plays": [f"{p['play']} {p['name']}" for p in sorted(sc.values(), key=lambda p: p["level"])[:5]],
    }
    print(json.dumps(data, indent=2))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="gtm.py", description=__doc__.split("\n")[0])
    p.add_argument("--profile", help="profile slug or path (default: nearest gtm/ folder, then config default)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("where").set_defaults(fn=cmd_where)
    s = sub.add_parser("init")
    s.add_argument("path")
    s.add_argument("--name")
    s.add_argument("--default", action="store_true")
    s.set_defaults(fn=cmd_init)
    sub.add_parser("profiles").set_defaults(fn=cmd_profiles)

    s = sub.add_parser("account")
    s.add_argument("action", choices=["upsert", "show", "list"])
    s.add_argument("--domain")
    s.add_argument("--name")
    s.add_argument("--market")
    s.add_argument("--tier", choices=["A", "B"])
    s.add_argument("--fit", type=int)
    s.add_argument("--fit-notes")
    s.add_argument("--status")
    s.add_argument("--crm-id")
    s.add_argument("--by")
    s.set_defaults(fn=cmd_account)

    s = sub.add_parser("signal")
    s.add_argument("action", choices=["add"])
    s.add_argument("--account", required=True)
    s.add_argument("--name")
    s.add_argument("--type", required=True)
    s.add_argument("--source", default="")
    s.add_argument("--note", default="")
    s.add_argument("--weight", type=float)
    s.add_argument("--ts")
    s.add_argument("--by")
    s.set_defaults(fn=cmd_signal)

    s = sub.add_parser("score")
    s.add_argument("--top", type=int)
    s.add_argument("--segment")
    s.add_argument("--now")
    s.add_argument("--json", action="store_true")
    s.add_argument("--save", action="store_true", help="write state/scores.json (read-only without it)")
    s.set_defaults(fn=cmd_score)

    s = sub.add_parser("audience")
    s.add_argument("--min-fit", type=int, default=70)
    s.add_argument("--segments", default="hot,nurture",
                   help="in_deal is excluded unless named here with founder approval")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_audience)

    s = sub.add_parser("handoff")
    s.add_argument("action", choices=["add", "list", "set"])
    s.add_argument("id", nargs="?")
    s.add_argument("--from", dest="frm")
    s.add_argument("--to")
    s.add_argument("--kind")
    s.add_argument("--account")
    s.add_argument("--summary")
    s.add_argument("--payload")
    s.add_argument("--status", default="open")
    s.add_argument("--note", default="")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_handoff)

    s = sub.add_parser("scorecard")
    s.add_argument("action", choices=["show", "set"])
    s.add_argument("play", nargs="?")
    s.add_argument("level", nargs="?", type=int)
    s.add_argument("--evidence", default="")
    s.add_argument("--next")
    s.add_argument("--by")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_scorecard)

    s = sub.add_parser("run")
    s.add_argument("action", choices=["log", "list"])
    s.add_argument("--agent")
    s.add_argument("--mode", default="run")
    s.add_argument("--summary", default="")
    s.add_argument("--metrics")
    s.add_argument("--last", type=int, default=20)
    s.set_defaults(fn=cmd_run)

    s = sub.add_parser("import", help="bulk upsert accounts from CSV")
    s.add_argument("file")
    s.add_argument("--by")
    s.set_defaults(fn=cmd_import)

    s = sub.add_parser("lint", help="check copy against the profile's copy_rules (file or - for stdin)")
    s.add_argument("file")
    s.set_defaults(fn=cmd_lint)

    sub.add_parser("status").set_defaults(fn=cmd_status)
    return p


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    if args.cmd == "handoff" and args.action == "set" and args.status == "open":
        raise SystemExit("handoff set needs --status claimed|done|dropped")
    if args.cmd == "handoff" and args.action == "add" and not all([args.frm, args.to, args.kind, args.summary]):
        raise SystemExit("handoff add needs --from --to --kind --summary")
    if args.cmd == "account" and args.action in ("upsert", "show") and not args.domain:
        raise SystemExit("--domain is required")
    if args.cmd == "scorecard" and args.action == "set" and (args.play is None or args.level is None):
        raise SystemExit("scorecard set PLAY LEVEL --evidence '...'")
    args.fn(args)


if __name__ == "__main__":
    main()
