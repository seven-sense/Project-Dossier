#!/usr/bin/env python3
"""Check a project dossier: blocks, contracts, flows and the flow log agree, and nothing personal leaks.

Usage:
  python3 -I plan/kit/tasks/project-dossier/dossier_check.py <dossier>/ [--deny <names.txt>] [--docs-only]

  --deny <file>   one name per line (# for comments), kept on your laptop, never in the dossier.
                  The check reports where a name was found by its line number in this file, never the name.
  --docs-only     skip the src/, tests/ and requirements checks. Only the kit's worked example uses it.

Prints every error and warning with its requirement (R1-R10) and a short code, then a coverage table.
Exits 0 when there are no errors, 1 when there are, 2 on bad usage. Standard library only.
The rules are in README.md section 6 of this task.
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime

FILES = {
    "readme": "README.md",
    "problem": "docs/01-problem.md",
    "arch": "docs/02-architecture.md",
    "contracts": "docs/03-contracts.md",
    "flows": "docs/04-flows.md",
    "adrs": "docs/05-decisions",
    "run": "docs/06-run-and-test.md",
    "risks": "docs/07-risks.md",
    "findings": "docs/08-findings.md",
    "blocks": "docs/blocks",
    "log": "logs/flow.sample.jsonl",
}
# Which requirement a file mainly serves, for errors that are about the file itself.
FILE_REQ = {"README.md": "R7", "docs/01-problem.md": "R1", "docs/02-architecture.md": "R2",
            "docs/03-contracts.md": "R4", "docs/04-flows.md": "R5", "docs/06-run-and-test.md": "R7",
            "docs/07-risks.md": "R9", "docs/08-findings.md": "R8"}
REQS = [f"R{i}" for i in range(1, 11)]
COVERS = {
    "R1": "problem: users, need, rules, success criteria, non-goals",
    "R2": "as-is and to-be; blocks table matches the diagram",
    "R3": "one doc per block; inputs, outputs, steps, errors",
    "R4": "every arrow has a contract with shape, example, test",
    "R5": "flows table; steps exist; sequence diagrams",
    "R6": "flow log fields; every flow replays from one trace",
    "R7": "README run steps; src/, tests/, requirements (comments: reviewer)",
    "R8": "3+ findings with file:line; 2+ complete ADRs",
    "R9": "no media, emails, phones, secrets or deny-listed names",
    "R10": "teach-back: scored by the mentor with the rubric",
}
LOG_FIELDS = ["ts", "app", "run", "trace", "block", "step", "event", "counts", "duration_ms", "error"]
ID_VALUE = re.compile(r"^(Unknown|[A-Za-z]{0,4}[-_]?\d[\w.-]{0,30})$")  # P02, f-000412, r-0915; not names
PLACEHOLDER = re.compile(r"^(\.\.\.|…|—|-|TODO|TBD|<[^>]*>)?$", re.I)
EMAIL = re.compile(r"[\w.+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+")
EMAIL_OK = re.compile(r"@example\.(com|org|net)$", re.I)  # RFC 2606 documentation domains
PHONE = re.compile(r"(?<![\w.:/-])(?:(?:\+|00)\d{1,3}[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?![\w-])"
                   r"|(?<![\w.:/-])\+\d{1,3}[\s-]\(?\d{2,4}\)?[\s-]\d{3,4}[\s-]?\d{3,4}(?![\w-])")
SECRET = re.compile(r"sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}"
                    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,}")
MEDIA_ERROR = {".jpg", ".jpeg", ".heic", ".bmp", ".tif", ".tiff", ".webp", ".wav", ".mp3", ".m4a", ".aac",
               ".flac", ".ogg", ".mp4", ".mov", ".avi", ".mkv", ".npy", ".npz", ".pkl", ".pickle", ".h5",
               ".pt", ".onnx", ".dat"}
MEDIA_WARN = {".png", ".gif", ".pdf", ".csv", ".xlsx", ".xls", ".db", ".sqlite"}
TEXT_EXT = {".md", ".txt", ".py", ".json", ".jsonl", ".csv", ".yaml", ".yml", ".toml", ".ini", ".cfg",
            ".js", ".ts", ".html", ".css", ".sh", ".ipynb", ".sql", ".java", ".c", ".cpp", ".h", ".go", ".rs"}
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache", ".mypy_cache"}
EDGE = re.compile(
    r"^(?P<a>[A-Za-z]\w*)(?:\s*(?:\[\(.*?\)\]|\(\(.*?\)\)|\(\[.*?\]\)|\[.*?\]|\(.*?\)|\{.*?\}))?"
    r"\s*(?:-->|-\.->|==>|---|-\.-|===)\s*(?:\|(?P<label>[^|]*)\|)?\s*"
    r"(?P<b>[A-Za-z]\w*)(?:\s*(?:\[\(.*?\)\]|\(\(.*?\)\)|\(\[.*?\]\)|\[.*?\]|\(.*?\)|\{.*?\}))?\s*;?$")
ARROW = re.compile(r"-->|-\.->|==>|---|-\.-|===")


class Report:
    def __init__(self):
        self.items = []  # (level, req, code, message, where)

    def error(self, req, code, msg, where=""):
        self.items.append(("ERROR", req, code, msg, where))

    def warn(self, req, code, msg, where=""):
        self.items.append(("WARN", req, code, msg, where))

    def count(self, level, req):
        return sum(1 for i in self.items if i[0] == level and i[1] == req)

    def lines(self, cap=6):
        seen = defaultdict(int)
        out = []
        for level, req, code, msg, where in self.items:
            seen[(level, code)] += 1
            if seen[(level, code)] <= cap:
                out.append(f"{level:<5} {req} {code}: {msg}" + (f" ({where})" if where else ""))
        for (level, code), n in seen.items():
            if n > cap:
                out.append(f"{level:<5} {code}: … and {n - cap} more like this")
        return out


# ---------- Markdown helpers ----------

def read(root, rel):
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def sections(text, level=2):
    """Map lower-cased heading text -> (heading line number, body lines) for headings of depth
    min(2, level)..level. A shallower heading ends a section; deeper ones stay in the body.
    Fenced code is never a heading."""
    out, current, start, body, fence = {}, None, 0, [], False
    for n, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else re.match(r"^(#{1,6})\s+(.*)$", line)
        if m and len(m.group(1)) <= level:
            if current is not None:
                out[current] = (start, body)
            keep = len(m.group(1)) >= min(2, level)
            current, start, body = (m.group(2).strip().lower() if keep else None), n, []
            continue
        if current is not None:
            body.append((n, line))
    if current is not None:
        out[current] = (start, body)
    return out


def find_section(secs, *names):
    for key, val in secs.items():
        if any(key == n or key.startswith(n) for n in names):
            return key, val
    return None, None


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_sep(line):
    return bool(re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$", line))


def filled(cell):
    return not PLACEHOLDER.match(cell.strip().strip("`").strip())


def table(body):
    """First Markdown table in a section body -> (headers, [(line number, {header: cell})])."""
    rows, headers = [], None
    lines = [(n, l) for n, l in body]
    i = 0
    while i < len(lines):
        n, line = lines[i]
        if line.strip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1][1]):
            headers = [h.lower() for h in cells(line)]
            i += 2
            while i < len(lines) and lines[i][1].strip().startswith("|"):
                vals = cells(lines[i][1])
                rows.append((lines[i][0], dict(zip(headers, vals + [""] * (len(headers) - len(vals))))))
                i += 1
            return headers, rows
        i += 1
    return headers, rows


def col(headers, *names):
    for h in headers or []:
        if any(h == n or h.startswith(n) for n in names):
            return h
    return None


def row_filled(row):
    """A row counts only if a cell after the first (the ID) is filled: 'SC1 | ... | ...' is empty."""
    vals = list(row.values())
    return any(filled(v) for v in (vals[1:] if len(vals) > 1 else vals))


def has_content(body):
    text = strip_comments("\n".join(l for _, l in body))
    for line in text.splitlines():
        s = line.strip()
        if not s or is_sep(s):
            continue
        if s.startswith("|"):
            continue  # judged below, via the table rows
        if filled(re.sub(r"^([-*+]|\d+\.)\s*", "", s)):
            return True
    _, rows = table(body)
    return any(row_filled(r) for _, r in rows)


def fences(text):
    """[(start line, kind, [body lines])] for every fenced block, plus the line of an unclosed fence."""
    out, open_at, kind, body = [], None, "", []
    for n, line in enumerate(text.splitlines(), start=1):
        s = line.strip()
        if s.startswith("```"):
            if open_at is None:
                open_at, kind, body = n, s[3:].strip().lower(), []
            else:
                out.append((open_at, kind, body))
                open_at = None
        elif open_at is not None:
            body.append((n, line))
    return out, open_at


def require_sections(rep, req, text, rel, names):
    secs = sections(text)
    for name in names:
        key, val = find_section(secs, name.lower())
        if key is None:
            rep.error(req, "section-missing", f"no '## {name}' section", rel)
        elif not has_content(val[1]):
            rep.error(req, "section-empty", f"'## {name}' is empty", f"{rel}:{val[0]}")
    return secs


# ---------- The checks ----------

def check_problem(rep, root):
    rel = FILES["problem"]
    text = read(root, rel)
    if text is None:
        return rep.error("R1", "file-missing", f"{rel} is missing")
    secs = require_sections(rep, "R1", text, rel, ["Users", "Need", "Rules", "Success criteria", "Non-goals"])
    key, val = find_section(secs, "success criteria")
    if key:
        _, rows = table(val[1])
        items = [r for _, r in rows if row_filled(r)]
        bullets = [l for _, l in val[1] if re.match(r"^\s*([-*+]|\d+\.)\s+\S", l)]
        if len(items) + len(bullets) < 2:
            rep.error("R1", "criteria-few", "give at least 2 measurable success criteria", f"{rel}:{val[0]}")


def check_architecture(rep, root):
    """Returns (blocks {id: name}, edges [(a, b, contract id or None, line)])."""
    rel = FILES["arch"]
    text = read(root, rel)
    if text is None:
        rep.error("R2", "file-missing", f"{rel} is missing")
        return {}, []
    secs = sections(text)
    for name in ("as-is", "to-be"):
        if find_section(secs, name)[0] is None:
            rep.error("R2", "view-missing", f"no '## {name.capitalize()}' section; label both views", rel)
    blocks = {}
    key, val = find_section(secs, "blocks")
    if key is None:
        rep.error("R2", "blocks-table-missing", "no '## Blocks' table: it defines the block IDs", rel)
    else:
        headers, rows = table(val[1])
        id_col = col(headers, "id")
        for n, row in rows:
            bid = row.get(id_col, "").strip("` ")
            if not re.match(r"^B\d+$", bid):
                if filled(bid):
                    rep.error("R2", "block-id", f"block ID {bid!r} is not B<n>", f"{rel}:{n}")
                continue
            if bid in blocks:
                rep.error("R2", "block-duplicate", f"{bid} is listed twice", f"{rel}:{n}")
            name_col = col(headers, "block", "name")
            blocks[bid] = row.get(name_col, "") if name_col else ""
        if len(blocks) < 3:
            rep.error("R2", "blocks-few", f"{len(blocks)} blocks; a dossier needs at least 3 you can tell apart",
                      f"{rel}:{val[0]}")
    edges = []
    key, val = find_section(secs, "to-be")
    if key:
        body_text = "\n".join(l for _, l in val[1])
        fl, _ = fences(body_text)
        charts = [(s, b) for s, k, b in fl if k == "mermaid" and b and
                  re.match(r"^\s*(flowchart|graph)\b", next((l for _, l in b if l.strip()), ""))]
        if not charts:
            rep.error("R2", "diagram-missing", "no Mermaid flowchart under '## To-be'", f"{rel}:{val[0]}")
        else:
            offset = val[0]
            for _, b in charts[:1]:
                for n, line in b:
                    s = line.strip()
                    if not s or re.match(r"^(flowchart|graph|subgraph|end\b|classDef|class |style |linkStyle|%%|click )", s):
                        continue
                    if len(ARROW.findall(s)) > 1:
                        rep.error("R2", "edge-chained", "one arrow per line, so each arrow can carry its contract",
                                  f"{rel}:{offset + n}")
                        continue
                    m = EDGE.match(s)
                    if not m:
                        if ARROW.search(s) or "--" in s:
                            rep.error("R2", "edge-unreadable", "write arrows as A -->|K1 what| B",
                                      f"{rel}:{offset + n}")
                        continue
                    label = (m.group("label") or "").strip()
                    k = re.match(r"^(K\d+)\b", label)
                    edges.append((m.group("a"), m.group("b"), k.group(1) if k else None, offset + n))
        nodes = {e[0] for e in edges} | {e[1] for e in edges}
        for a, b, _, n in edges:
            for node in (a, b):
                if re.match(r"^B\d+$", node) and node not in blocks:
                    rep.error("R2", "edge-unknown-block", f"{node} is in the diagram but not in the Blocks table",
                              f"{rel}:{n}")
        for bid in blocks:
            if bid not in nodes:
                rep.error("R2", "block-not-drawn", f"{bid} is in the Blocks table but has no arrow in the to-be diagram",
                          rel)
    return blocks, edges


def check_blocks(rep, root, blocks):
    """Returns {block id: {"steps": n, "events": set, "file": rel}}."""
    info = {}
    bdir = os.path.join(root, FILES["blocks"])
    files = sorted(f for f in os.listdir(bdir) if f.endswith(".md")) if os.path.isdir(bdir) else []
    by_id = defaultdict(list)
    for f in files:
        m = re.match(r"^(B\d+)-[\w-]+\.md$", f)
        if not m:
            rep.error("R3", "block-file-name", f"{f} should be named B<n>-<name>.md", FILES["blocks"])
            continue
        by_id[m.group(1)].append(f)
    for bid, fs in by_id.items():
        if len(fs) > 1:
            rep.error("R3", "block-file-duplicate", f"{bid} has {len(fs)} docs: {', '.join(fs)}", FILES["blocks"])
        if bid not in blocks:
            rep.error("R3", "block-doc-orphan", f"{fs[0]} has no row in the Blocks table of 02-architecture.md",
                      FILES["blocks"])
    for bid in blocks:
        if bid not in by_id:
            rep.error("R3", "block-doc-missing", f"{bid} has no docs/blocks/{bid}-<name>.md", FILES["blocks"])
    for bid, fs in by_id.items():
        rel = f"{FILES['blocks']}/{fs[0]}"
        text = read(root, rel) or ""
        first = next((l for l in text.splitlines() if l.startswith("# ")), "")
        if not re.match(rf"^# {bid}\b", first):
            rep.error("R3", "block-heading", f"the title should start with '# {bid}'", rel)
        if not re.search(r"\*\*Responsibility[^*]*\*\*\s*\S", text) or re.search(r"\*\*Responsibility[^*]*\*\*\s*\.\.\.", text):
            rep.warn("R3", "block-responsibility", "say the block's responsibility in one sentence", rel)
        secs = require_sections(rep, "R3", text, rel, ["Inputs", "Outputs", "Steps", "Errors"])
        steps = []
        key, val = find_section(secs, "steps")
        if key:
            steps = [int(m.group(1)) for _, l in val[1] for m in [re.match(r"^(\d+)\.\s+\S", l)] if m]
            if steps and steps != list(range(1, len(steps) + 1)):
                rep.error("R3", "steps-numbering", f"steps must be numbered 1..n; found {steps}", f"{rel}:{val[0]}")
        events = set()
        key, val = find_section(secs, "log events")
        if key is None:
            rep.warn("R3", "events-table-missing", "no '## Log events' table", rel)
        else:
            headers, rows = table(val[1])
            ecol = col(headers, "event")
            for _, row in rows:
                ev = row.get(ecol, "").strip("` ") if ecol else ""
                if filled(ev):
                    events.add(ev)
        info[bid] = {"steps": len(steps), "events": events, "file": rel}
    return info


def check_contracts(rep, root, edges, docs_only):
    rel = FILES["contracts"]
    text = read(root, rel)
    if text is None:
        return rep.error("R4", "file-missing", f"{rel} is missing")
    for a, b, k, n in edges:
        if k is None:
            rep.error("R4", "edge-no-contract", f"arrow {a} → {b} has no contract ID; start its label with K<n>",
                      f"{FILES['arch']}:{n}")
    tables = []
    for _, (start, body) in sections(text, level=1).items():
        tables.append(table(body))
    headers, rows = next(((h, r) for h, r in tables if h and col(h, "id") and col(h, "from")), (None, []))
    if headers is None:
        return rep.error("R4", "contracts-table-missing", "no table with ID and From → To columns", rel)
    c_id, c_from, c_shape = col(headers, "id"), col(headers, "from"), col(headers, "shape")
    c_ex, c_test = col(headers, "example"), col(headers, "test")
    for name, c in (("Shape", c_shape), ("Example", c_ex), ("Test", c_test)):
        if c is None:
            rep.error("R4", "contracts-column-missing", f"the contracts table has no {name} column", rel)
    used = defaultdict(list)
    for a, b, k, _ in edges:
        if k:
            used[k].append((a, b))
    seen = {}
    for n, row in rows:
        kid = row.get(c_id, "").strip("` ")
        if not re.match(r"^K\d+$", kid):
            if filled(kid):
                rep.error("R4", "contract-id", f"contract ID {kid!r} is not K<n>", f"{rel}:{n}")
            continue
        if kid in seen:
            rep.error("R4", "contract-duplicate", f"{kid} has two rows", f"{rel}:{n}")
        seen[kid] = n
        if kid not in used:
            rep.error("R4", "contract-no-arrow", f"{kid} labels no arrow in the to-be diagram", f"{rel}:{n}")
        for name, c in (("shape", c_shape), ("example", c_ex), ("test", c_test)):
            if c and not filled(row.get(c, "")):
                rep.error("R4", f"contract-no-{name}", f"{kid} has no {name}", f"{rel}:{n}")
        ends = re.split(r"→|->", row.get(c_from, ""), maxsplit=1)
        for a, b in used.get(kid, []):
            if len(ends) < 2 or not re.search(rf"\b{a}\b", ends[0]) or not re.search(rf"\b{b}\b", ends[1]):
                rep.error("R4", "contract-ends", f"{kid} is drawn {a} → {b} but its row says {row.get(c_from, '')!r}",
                          f"{rel}:{n}")
        if c_test and not docs_only and filled(row.get(c_test, "")):
            path = row[c_test].strip("` ").split("::")[0].strip()
            if path and not os.path.isfile(os.path.join(root, path)):
                rep.error("R4", "contract-test-missing", f"{kid}'s test file {path} doesn't exist", f"{rel}:{n}")
    for kid in used:
        if kid not in seen:
            rep.error("R4", "contract-missing", f"{kid} is on an arrow but has no row", rel)
    return len(seen)


def check_flows(rep, root, blocks, info):
    """Returns [(flow id, [(block, step)], proving event, line)]."""
    rel = FILES["flows"]
    text = read(root, rel)
    if text is None:
        rep.error("R5", "file-missing", f"{rel} is missing")
        return []
    headers, rows = None, []
    for _, (start, body) in sections(text, level=1).items():
        h, r = table(body)
        if h and col(h, "id") and col(h, "steps"):
            headers, rows = h, r
            break
    if headers is None:
        rep.error("R5", "flows-table-missing", "no table with ID and Steps columns", rel)
        return []
    c_id, c_steps, c_proof = col(headers, "id"), col(headers, "steps"), col(headers, "proves", "proof", "event")
    flows = []
    for n, row in rows:
        fid = row.get(c_id, "").strip("` ")
        if not re.match(r"^F\d+$", fid):
            continue
        steps = [(m.group(1), int(m.group(2))) for m in re.finditer(r"\b(B\d+)\.(\d+)\b", row.get(c_steps, ""))]
        if not steps:
            rep.error("R5", "flow-no-steps", f"{fid} lists no steps as B<n>.<step>", f"{rel}:{n}")
        for b, s in steps:
            if b not in blocks:
                rep.error("R5", "flow-unknown-block", f"{fid} uses {b}, which is not in the Blocks table", f"{rel}:{n}")
            elif b in info and not 1 <= s <= info[b]["steps"]:
                rep.error("R5", "flow-unknown-step", f"{fid} uses {b}.{s}, but {b} has {info[b]['steps']} steps",
                          f"{rel}:{n}")
        proof = row.get(c_proof, "").strip("` ") if c_proof else ""
        if not filled(proof):
            rep.error("R5", "flow-no-proof", f"{fid} names no log event that proves it", f"{rel}:{n}")
        elif not any(proof in i["events"] for i in info.values()):
            rep.error("R5", "flow-proof-unknown", f"{fid}'s event {proof!r} is in no block's Log events table",
                      f"{rel}:{n}")
        flows.append((fid, steps, proof, n))
    if len(flows) < 3:
        rep.error("R5", "flows-few", f"{len(flows)} flows; give the main flow and at least 2 error flows", rel)
    fl, _ = fences(text)
    seqs = sum(1 for _, k, b in fl if k == "mermaid" and
               next((l for _, l in b if l.strip()), "").strip().startswith("sequenceDiagram"))
    if seqs < 3:
        rep.error("R5", "sequences-few", f"{seqs} sequence diagrams; draw the main flow and 2 error flows", rel)
    return flows


def check_log(rep, root, blocks, info, flows):
    rel = FILES["log"]
    text = read(root, rel)
    if text is None:
        rep.error("R6", "file-missing", f"{rel} is missing: save a scrubbed log from one real run")
        return 0, 0, 0
    traces = defaultdict(list)
    runs, events_seen, blocks_seen, n_lines = set(), set(), set(), 0
    for n, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        n_lines += 1
        where = f"{rel}:{n}"
        try:
            row = json.loads(line)
        except ValueError as exc:
            rep.error("R6", "log-json", f"not JSON ({exc.msg})", where)
            continue
        if not isinstance(row, dict):
            rep.error("R6", "log-json", "each line must be one JSON object", where)
            continue
        missing = [f for f in LOG_FIELDS if f not in row]
        if missing:
            rep.error("R6", "log-field-missing", f"missing {', '.join(missing)}", where)
        try:
            datetime.fromisoformat(str(row.get("ts", "")).replace("Z", "+00:00"))
        except ValueError:
            rep.error("R6", "log-ts", f"ts {row.get('ts')!r} is not ISO 8601", where)
        b, s, ev = row.get("block"), row.get("step"), row.get("event")
        if b not in blocks:
            rep.error("R6", "log-unknown-block", f"block {b!r} is not in the Blocks table", where)
        elif not isinstance(s, int) or isinstance(s, bool) or (b in info and not 1 <= s <= info[b]["steps"]):
            rep.error("R6", "log-unknown-step", f"step {s!r} is not a step of {b}", where)
        elif b in info and ev not in info[b]["events"]:
            rep.error("R6", "log-unknown-event", f"event {ev!r} is not in {b}'s Log events table", where)
        counts = row.get("counts")
        if not isinstance(counts, dict):
            rep.error("R6", "log-counts", "counts must be an object", where)
        else:
            for k, v in counts.items():
                ok = (isinstance(v, (int, float)) and not isinstance(v, bool)) or v is None or \
                     (isinstance(v, str) and ID_VALUE.match(v))
                if not ok:
                    rep.error("R6", "log-counts-text",
                              f"counts.{k} holds text; counts take numbers and IDs only (P02, f-000412)", where)
        d = row.get("duration_ms")
        if not isinstance(d, (int, float)) or isinstance(d, bool) or d < 0:
            rep.error("R6", "log-duration", f"duration_ms {d!r} must be a number ≥ 0", where)
        if row.get("error") is not None and not isinstance(row.get("error"), str):
            rep.error("R6", "log-error-field", "error must be null or a string", where)
        traces[(row.get("run"), row.get("trace"))].append((b, s))
        runs.add(row.get("run"))
        events_seen.add(ev)
        blocks_seen.add(b)
    if n_lines == 0:
        rep.error("R6", "log-empty", "the flow log has no lines", rel)
    for fid, steps, proof, n in flows:
        if not steps:
            continue
        if not any(is_subsequence(steps, path) for path in traces.values()):
            rep.error("R6", "flow-no-replay",
                      f"{fid} doesn't replay: no single trace visits {' → '.join(f'{b}.{s}' for b, s in steps)} in order",
                      f"{FILES['flows']}:{n}")
        if filled(proof) and proof not in events_seen:
            rep.error("R6", "flow-proof-not-logged", f"{fid}'s event {proof!r} never appears in the log",
                      f"{FILES['flows']}:{n}")
    for bid in blocks:
        if bid not in blocks_seen:
            rep.warn("R6", "block-never-logged", f"{bid} never appears in the flow log", rel)
    return n_lines, len(runs), len(traces)


def is_subsequence(steps, path):
    it = iter(path)
    return all(any(p == s for p in it) for s in steps)


def check_source(rep, root, blocks, docs_only):
    text = read(root, FILES["readme"])
    if text is None:
        rep.error("R7", "file-missing", "README.md is missing")
    else:
        secs = sections(text, level=3)
        key, val = None, None
        for k, v in secs.items():
            if k and re.search(r"\brun\b", k):
                key, val = k, v
                break
        if key is None:
            rep.error("R7", "readme-no-run", "README.md has no 'Run it' section", FILES["readme"])
        elif "```" not in "\n".join(l for _, l in val[1]):
            rep.error("R7", "readme-run-no-commands", "the run section has no commands in a code block",
                      f"{FILES['readme']}:{val[0]}")
    if read(root, FILES["run"]) is None:
        rep.error("R7", "file-missing", f"{FILES['run']} is missing")
    if docs_only:
        return
    src = os.path.join(root, "src")
    src_files = [os.path.join(d, f) for d, _, fs in os.walk(src) for f in fs
                 if os.path.splitext(f)[1] in TEXT_EXT] if os.path.isdir(src) else []
    if not src_files:
        rep.error("R7", "src-missing", "src/ holds no source files")
    tdir = os.path.join(root, "tests")
    tests = [f for d, _, fs in os.walk(tdir) for f in fs if re.match(r"^(test_.*|.*_test)\.\w+$", f)] \
        if os.path.isdir(tdir) else []
    if not tests:
        rep.error("R7", "tests-missing", "tests/ holds no test_*.py files: add an empty input, a broken input and one contract test")
    if not any(os.path.isfile(os.path.join(root, f)) for f in
               ("requirements.txt", "pyproject.toml", "package.json", "environment.yml", "Pipfile")):
        rep.error("R7", "requirements-missing", "no requirements.txt (or pyproject.toml / package.json)")
    tagged = set()
    for path in src_files:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = re.search(r"(#|//|/\*|\"\"\"|''')(.*)", line)
                if m:
                    tagged.update(re.findall(r"\bB\d+\b", m.group(2)))
    for bid in blocks:
        if src_files and bid not in tagged:
            rep.warn("R7", "block-not-tagged", f"no code comment in src/ names {bid}")


def check_findings_and_adrs(rep, root):
    rel = FILES["findings"]
    text = read(root, rel)
    n_findings = 0
    if text is None:
        rep.error("R8", "file-missing", f"{rel} is missing")
    else:
        headers, rows = None, []
        for _, (start, body) in sections(text, level=1).items():
            h, r = table(body)
            if h and col(h, "id"):
                headers, rows = h, r
                break
        c_id, c_ev = col(headers, "id"), col(headers, "evidence")
        for n, row in rows:
            fid = row.get(c_id, "").strip("` ") if c_id else ""
            if not filled(fid):
                continue
            n_findings += 1
            evidence = row.get(c_ev, "") if c_ev else " ".join(row.values())
            if not re.search(r"[\w./-]+\.\w+:\d+", evidence):
                rep.error("R8", "finding-no-evidence", f"{fid} has no file:line evidence", f"{rel}:{n}")
        if n_findings < 3:
            rep.error("R8", "findings-few", f"{n_findings} findings; record at least 3 bugs or doc/code mismatches", rel)
    adir = os.path.join(root, FILES["adrs"])
    adrs = sorted(f for f in os.listdir(adir) if re.match(r"^ADR-\d+.*\.md$", f)) if os.path.isdir(adir) else []
    if len(adrs) < 2:
        rep.error("R8", "adrs-few", f"{len(adrs)} ADRs in {FILES['adrs']}/; write 2–4 past decisions")
    for f in adrs:
        arel = f"{FILES['adrs']}/{f}"
        require_sections(rep, "R8", read(root, arel) or "", arel, ["Context", "Options", "Decision", "Consequences"])
    return n_findings, len(adrs)


def check_safety(rep, root, deny_path):
    risks = read(root, FILES["risks"])
    if risks is None:
        rep.error("R9", "file-missing", f"{FILES['risks']} is missing")
    else:
        require_sections(rep, "R9", risks, FILES["risks"], ["Privacy"])
    deny = []
    if deny_path:
        with open(deny_path, encoding="utf-8") as fh:
            for n, line in enumerate(fh, start=1):
                name = line.split("#", 1)[0].strip()
                if len(name) >= 2:
                    deny.append((n, re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", re.I)))
    else:
        rep.warn("R9", "no-deny-list", "no --deny file given, so real names were not scanned for")
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in fs:
            path = os.path.join(d, f)
            rel = os.path.relpath(path, root)
            ext = os.path.splitext(f)[1].lower()
            if ext in MEDIA_ERROR:
                rep.error("R9", "media-file", "photos, audio, video and saved encodings are never committed", rel)
                continue
            if ext in MEDIA_WARN:
                rep.warn("R9", "data-file", "check this is a diagram or synthetic data, with no real people in it", rel)
            if ext not in TEXT_EXT and f not in ("Makefile", "Dockerfile", ".gitignore", ".env"):
                continue
            if f == ".env" or f.endswith(".env"):
                rep.error("R9", "env-file", "an .env file usually holds secrets; keep it out", rel)
            with open(path, encoding="utf-8", errors="replace") as fh:
                for n, line in enumerate(fh, start=1):
                    where = f"{rel}:{n}"
                    for m in EMAIL.finditer(line):
                        if not EMAIL_OK.search(m.group(0)):
                            rep.error("R9", "pii-email", "an email address", where)
                    if PHONE.search(line):
                        rep.error("R9", "pii-phone", "something that looks like a phone number", where)
                    if SECRET.search(line):
                        rep.error("R9", "secret", "something that looks like an API key or private key", where)
                    for dn, rx in deny:
                        if rx.search(line):
                            rep.error("R9", "pii-name", f"deny-list entry on line {dn} of your --deny file", where)
    fence_req = dict(FILE_REQ)
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in fs:
            if f.endswith(".md"):
                rel = os.path.relpath(os.path.join(d, f), root)
                _, open_at = fences(read(root, rel) or "")
                if open_at:
                    req = fence_req.get(rel, "R3" if rel.startswith(FILES["blocks"]) else "R8"
                                        if rel.startswith(FILES["adrs"]) else "R7")
                    rep.error(req, "fence-open", "a code fence is never closed", f"{rel}:{open_at}")


def check_ids_used(rep, root, blocks):
    """Warn on block IDs mentioned in docs but not defined."""
    for d, dirs, fs in os.walk(os.path.join(root, "docs")):
        for f in fs:
            if not f.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(d, f), root)
            for n, line in enumerate((read(root, rel) or "").splitlines(), start=1):
                for bid in set(re.findall(r"(?<![\w-])B\d+(?![\w-])", line)):
                    if blocks and bid not in blocks:
                        rep.warn("R2", "block-id-undefined", f"{bid} is mentioned but not in the Blocks table",
                                 f"{rel}:{n}")


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dossier")
    ap.add_argument("--deny", help="local file of real names to scan for (never commit it)")
    ap.add_argument("--docs-only", action="store_true", help="skip src/, tests/ and requirements (worked example)")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.dossier)
    if not os.path.isdir(root):
        print(f"{args.dossier}: not a folder")
        return 2
    if args.deny and not os.path.isfile(args.deny):
        print(f"--deny {args.deny}: no such file")
        return 2
    if args.deny and os.path.commonpath([root, os.path.abspath(args.deny)]) == root:
        print("--deny: keep the deny-list outside the dossier, so it is never committed")
        return 2

    rep = Report()
    check_problem(rep, root)
    blocks, edges = check_architecture(rep, root)
    info = check_blocks(rep, root, blocks)
    n_contracts = check_contracts(rep, root, edges, args.docs_only) or 0
    flows = check_flows(rep, root, blocks, info)
    n_lines, n_runs, n_traces = check_log(rep, root, blocks, info, flows)
    check_source(rep, root, blocks, args.docs_only)
    n_findings, n_adrs = check_findings_and_adrs(rep, root)
    check_safety(rep, root, args.deny)
    check_ids_used(rep, root, blocks)

    errors = sum(1 for i in rep.items if i[0] == "ERROR")
    warnings = len(rep.items) - errors
    print(f"{args.dossier}: {len(blocks)} blocks, {n_contracts} contracts, {len(flows)} flows, "
          f"{n_lines} log lines ({n_runs} runs, {n_traces} traces), {n_findings} findings, {n_adrs} ADRs"
          + ("  [docs-only]" if args.docs_only else ""))
    for line in rep.lines():
        print("  " + line)
    print("\n  req  status  err  warn  what is checked")
    for req in REQS:
        e, w = rep.count("ERROR", req), rep.count("WARN", req)
        status = "human" if req == "R10" else ("redo" if e else "ok")
        print(f"  {req:<4} {status:<7} {e:>3}  {w:>4}  {COVERS[req]}")
    print(f"\n  {errors} errors, {warnings} warnings. "
          + ("Fix the errors, then ask your reviewer." if errors else "Ready for review."))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
