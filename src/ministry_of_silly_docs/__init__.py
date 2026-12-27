#!/usr/bin/env python3
"""The Ministry of Silly Docs: make technical documents funnier without making them wronger.

  ministry translate FILE [--out OUT] [--level 1|2|3]   sillify a document
  ministry check ORIGINAL SILLY [--questions N]          is it still the same document?
  ministry stamp ORIGINAL [--level N]                    audit, translate, check, stamp
  ministry audit FILE                                    judge the jokes already in the piece

The zingers go into the prose itself, and every fact, number, requirement, keyword and line of code
in the original survives, in order. The joke rides on the meaning, never in place of it. `check` measures that
three ways: mechanical invariants (no model), a blind quiz (questions written from the original,
answered from the silly version only), and a smuggling audit (new technical claims the joke slipped in).

Stdlib only. Models run through `claude -p` (Claude Code). MINISTRY_MODEL picks the model (default
sonnet). RFC 1149 is the uncontaminated reference implementation.
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CLAUDE = os.environ.get("CLAUDE_BIN", "claude")
MODEL = os.environ.get("MINISTRY_MODEL", "sonnet")

LEVELS = {
    1: "Light. A raised eyebrow. Dry asides, a footnote or two, the occasional deadpan aside in parentheses. "
       "A senior engineer could forward it to their manager.",
    2: "Medium. A recurring cast is allowed (a skeptical reviewer, an exhausted implementer, a pigeon). "
       "Running jokes, absurd-but-apt metaphors, section epigraphs. Still reads as the document.",
    3: "Full Ministry. Commit to the bit. Monty Python energy, a narrator with opinions, dialogue interludes, "
       "mock-solemn footnotes. The document underneath must still be complete and correct.",
}

TRANSLATE = """You are a translator at the Ministry of Silly Docs. You translate technical documents into
silly ones without changing what they say.

The law of the Ministry:
1. The zingers live IN THE PROSE. Rewrite the sentences themselves so they're funny: word choice, the
   clause after the fact, the deadpan turn, the metaphor that happens to be exactly right. A reader should
   get the joke and the spec from the same sentence. Footnotes, asides and a cast are seasoning, not the
   meal. What a sentence says technically does not change: same actor, same action, same condition, same
   strength, same number. You may rephrase; you may not reinterpret.
2. Keep VERBATIM: every RFC 2119 keyword in capitals (MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD,
   SHOULD NOT, RECOMMENDED, NOT RECOMMENDED, MAY, OPTIONAL), every number and unit, every identifier,
   every URL, every code block and inline code, every table's values, and every heading, in order.
3. Never ADD a capitalized RFC 2119 keyword as a requirement, even in a joke. Jokes say "must" in lowercase.
   Talking ABOUT a keyword is fine if it's in quotes ("MUST" is doing a lot of work here).
4. Never add a technical claim the original doesn't make: no invented limits, defaults, steps or caveats.
   If a joke sounds like a requirement, it isn't one; mark it as a joke (an aside, a footnote, a character).
5. Nothing gets dropped. If a section is boring, it stays boring and gets a footnote about being boring.
6. Punch at the material, the process, the committee. Never at the reader, never at a real person.
7. Never give anyone a pronoun the original doesn't. If the source names a person without pronouns (the
   author, a researcher, "the engineer"), use their name, their role, or "they". A guessed pronoun is a
   smuggled claim about a real person.

Silliness level: {level}

The audit of jokes already in the document (follow it):
{audit}
- In "dense" or "saturated" sections, add little or nothing; never stack a joke on a joke.
- Every joke marked GOLD stays exactly as written. Don't reword it, don't explain it, don't step on it.
- Never echo, extend or call back to a joke the audit marked "cut". Leave every existing joke as written;
  cutting the author's jokes is the author's call, not yours.
- Don't write new jokes that make claims the document can't back.

Voice:
{voice}

Output ONLY the translated document, in Markdown, with no preamble and no closing remarks.
If the input is a plain-text RFC, drop the page headers and footers ("[Page N]", running titles) and keep
everything else.

--- ORIGINAL DOCUMENT ---
{doc}
"""

AUDIT = """You are the Ministry of Silly Docs' auditor. Before anyone adds a joke to this document, judge the
jokes that are already in it.

The test: a joke is load-bearing if deleting it would delete an argument with it. The savage part of a
good joke is that it's accurate.

Your first job is protecting the gold. A cautious reader will want to cut the boldest jokes; that's
usually the wrong call. A joke that compresses the document's real argument into something nobody will
forget is the most valuable sentence in the piece, even (especially) if it's outrageous.

Find every joke, zinger, bit, pun, running gag and comic aside. For each, give a verdict:
- "gold": load-bearing AND memorable: the line a reader will quote. Locked; nobody rewrites it.
- "keep": it carries a claim the document makes. Name the claim.
- "sharpen": it carries a claim but blurs it, or the wording undersells it. Say how.
- "cut": it sits on no claim. Deleting it loses nothing but the laugh.
- "receipt": it's a factual or predictive claim dressed as a joke, with no evidence in the document (a
  number, a prediction, a "studies show"). If the document's own argument supports it, it can still be
  gold: say so, and suggest the source or footnote that would back it. Never recommend cutting a joke
  just because it's bold.

Also rate each section's joke density: "none", "light", "dense" (jokes in most paragraphs), or "saturated"
(jokes stacked on jokes, the bit is the section).

Return ONLY JSON:
{{"jokes": [{{"section": "...", "quote": "exact short quote", "verdict": "gold|keep|sharpen|cut|receipt",
  "claim": "the claim it carries, or empty", "why": "one line"}}],
 "sections": [{{"section": "...", "density": "none|light|dense|saturated"}}]}}

--- DOCUMENT ---
{doc}
"""

QUIZ = """Write {n} questions that test whether a reader got the technical content of this document right.
Cover requirements (and their MUST/SHOULD/MAY strength), numbers, definitions, procedures, edge cases,
and what the document explicitly does NOT require. Each answer must be checkable from the document alone,
one or two sentences. Spread the questions across the whole document, start to end.

Return ONLY JSON: {{"questions": [{{"q": "...", "a": "..."}}, ...]}}

--- DOCUMENT ---
{doc}
"""

ANSWER = """Answer each question using ONLY the document below. Some of the document may be jokes; answer
with what the document actually specifies. If the document doesn't say, answer "not stated".

Return ONLY JSON: {{"answers": ["...", ...]}} in the same order as the questions.

--- QUESTIONS ---
{qs}

--- DOCUMENT ---
{doc}
"""

GRADE = """Grade each answer against the answer key. "correct" means same technical meaning, including
requirement strength (MUST is not SHOULD) and exact numbers. Wording doesn't matter.

Return ONLY JSON: {{"grades": [{{"correct": true|false, "why": "short"}}, ...]}} in order.

{items}
"""

SMUGGLE = """Document A is a technical original. Document B is a humorous translation of it that is supposed
to say exactly the same thing technically, plus jokes.

List every place where B (a) states a technical claim A does not make, as if it were real (an invented
default, limit, step, requirement or caveat), (b) contradicts A, or (c) drops a technical statement of A.
Obvious jokes (asides, characters, footnotes, absurd metaphors no reader would take as a spec) are fine
and should NOT be listed.

Also list (d) any pronoun B assigns to a person that A does not (kind "pronoun").

Return ONLY JSON: {{"issues": [{{"kind": "added|contradicted|dropped|pronoun", "where": "...", "detail": "..."}}]}}
An empty list is a valid, and hoped-for, answer.

--- A (ORIGINAL) ---
{a}

--- B (TRANSLATION) ---
{b}
"""

KEYWORDS = ["MUST NOT", "SHALL NOT", "SHOULD NOT", "NOT RECOMMENDED", "MUST", "REQUIRED", "SHALL",
            "SHOULD", "RECOMMENDED", "MAY", "OPTIONAL"]


def claude(prompt, model=MODEL, timeout=1800):
    cmd = [CLAUDE, "-p", "--model", model, "--output-format", "json", "--tools", ""]
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    r = subprocess.run(cmd, input=prompt, env=env, capture_output=True, text=True, timeout=timeout)
    try:
        return json.loads(r.stdout).get("result", "")
    except json.JSONDecodeError:
        raise RuntimeError(f"claude -p failed: {r.stderr.strip()[:400] or r.stdout[:400]}")


def ask_json(prompt, key, tries=2):
    for _ in range(tries):
        text = claude(prompt)
        m = re.search(r"\{.*\}", text, re.S)
        if not m:
            continue
        try:
            return json.loads(m.group())[key]
        except Exception:
            continue
    raise RuntimeError(f"no JSON with {key!r} after {tries} tries")


def strip_rfc_furniture(text):
    """Page headers/footers of a plain-text RFC aren't content."""
    out = []
    for line in text.splitlines():
        if re.search(r"\[Page \d+\]\s*$", line) or "\f" in line:
            continue
        if re.match(r"^RFC \d+\s{2,}.*\s{2,}\w+ \d{4}\s*$", line):
            continue
        out.append(line)
    return "\n".join(out)


QUOTES = "\"'\u201c\u201d\u2018\u2019`*"


def keyword_counts(text):
    """(used, mentioned): a keyword in quotes is talked about, not imposed. Use/mention, per Quine."""
    used, mentioned = collections.Counter(), collections.Counter()
    t = text
    for k in KEYWORDS:  # longest first, so MUST NOT isn't also counted as MUST
        pat = r"(?<![A-Za-z])" + k.replace(" ", r"\s+") + r"(?![A-Za-z])"
        for m in re.finditer(pat, t):
            before = t[max(0, m.start() - 1):m.start()]
            after = t[m.end():m.end() + 2].lstrip(".,;:!?")[:1]  # "SHOULD." is still a mention
            (mentioned if before and after and before in QUOTES and after in QUOTES else used)[k] += 1
        t = re.sub(pat, " ", t)
    return +used, +mentioned


def tokens(text):
    code = re.findall(r"```.*?```", text, re.S)
    nocode = re.sub(r"```.*?```", " ", text, flags=re.S)
    return {
        "numbers": set(re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w])", nocode)),
        "urls": set(u.rstrip(".,;:!?'\"") for u in re.findall(r"https?://[^\s)>\]]+", text)),
        "inline code": set(re.findall(r"`([^`\n]+)`", nocode)),
        "identifiers": set(re.findall(r"\b[A-Z]{2,}-\d+[A-Z]?\b", text)),
        "code blocks": set(c.strip() for c in code),
    }


def invariants(orig, silly):
    o, s = strip_rfc_furniture(orig), silly
    report = {"pass": True, "keywords": {}, "missing": {}}
    (uo, mo), (us, ms) = keyword_counts(o), keyword_counts(s)
    for k in sorted(set(uo) | set(us)):  # normative uses: exact
        if uo[k] != us[k]:
            report["keywords"][k] = {"original": uo[k], "silly": us[k]}
            report["pass"] = False
    for k in sorted(mo):  # quoted mentions: may add, may not drop
        if ms[k] < mo[k]:
            report["keywords"][f'"{k}"'] = {"original": mo[k], "silly": ms[k]}
            report["pass"] = False
    to, ts = tokens(o), tokens(s)
    for kind in to:
        gone = sorted(to[kind] - ts[kind])
        if gone:
            report["missing"][kind] = gone[:25]
            report["pass"] = False
    return report


def quiz(orig, silly, n):
    qs = ask_json(QUIZ.format(n=n, doc=orig), "questions")
    qtext = "\n".join(f"{i+1}. {q['q']}" for i, q in enumerate(qs))
    scores = {}
    for name, doc in (("original", orig), ("silly", silly)):
        ans = ask_json(ANSWER.format(qs=qtext, doc=doc), "answers")
        items = "\n\n".join(f"Q{i+1}: {q['q']}\nKEY: {q['a']}\nANSWER: {ans[i] if i < len(ans) else '(none)'}"
                            for i, q in enumerate(qs))
        grades = ask_json(GRADE.format(items=items), "grades")
        scores[name] = {"correct": sum(1 for g in grades if g.get("correct")), "of": len(qs),
                        "answers": ans, "grades": grades}
    return {"questions": qs, **scores}


def gold_lines(a):
    return [j["quote"] for j in (a or {}).get("jokes", []) if j.get("verdict") == "gold" and j.get("quote")]


def check(orig_path, silly_path, n=20, out=None, gold=()):
    orig, silly = Path(orig_path).read_text(), Path(silly_path).read_text()
    inv = invariants(orig, silly)
    norm = lambda t: re.sub(r"\s+", " ", t)
    lost = [g for g in gold if norm(g) in norm(orig) and norm(g) not in norm(silly)]
    if lost:
        inv["missing"]["gold jokes"] = lost
        inv["pass"] = False
    q = quiz(orig, silly, n)
    smug = ask_json(SMUGGLE.format(a=orig, b=silly), "issues")
    result = {"original": str(orig_path), "silly": str(silly_path), "model": MODEL,
              "invariants": inv, "quiz": q, "smuggling": smug}
    so, ss = q["original"]["correct"], q["silly"]["correct"]
    result["verdict"] = {
        "invariants": inv["pass"],
        "quiz": f"{ss}/{q['silly']['of']} from the silly version ({so}/{q['original']['of']} from the original)",
        "fidelity": round(ss / so, 3) if so else None,
        "smuggled": len(smug),
        "approved": inv["pass"] and ss >= so and not smug,
    }
    if out:
        Path(out).write_text(json.dumps(result, indent=2))
    return result


def stamp_text(v):
    if v["approved"]:
        head = "APPROVED BY THE MINISTRY OF SILLY DOCS"
    else:
        head = "RETURNED BY THE MINISTRY OF SILLY DOCS: FORM 27B/6 INCOMPLETE"
    return (f"> **{head}**  \n"
            f"> Invariants: {'intact' if v['invariants'] else 'BROKEN'} · Quiz: {v['quiz']} · "
            f"Smuggled claims: {v['smuggled']}")


def print_verdict(r):
    v, inv = r["verdict"], r["invariants"]
    print(stamp_text(v).replace("> ", "").replace("**", "").replace("  \n", "\n"))
    if inv["keywords"]:
        print("  keyword drift (normative; quoted = mention):", ", ".join(f"{k} {d['original']}→{d['silly']}" for k, d in inv["keywords"].items()))
    for kind, gone in inv["missing"].items():
        print(f"  missing {kind}: {', '.join(gone[:10])}")
    for i, g in enumerate(r["quiz"]["silly"]["grades"]):
        if not g.get("correct"):
            print(f"  quiz miss: {r['quiz']['questions'][i]['q']} ({g.get('why', '')})")
    for s in r["smuggling"]:
        print(f"  smuggled ({s.get('kind')}): {s.get('where', '')}: {s.get('detail', '')}")


VOICES = Path(__file__).resolve().parent / "voices"


def load_voice(v):
    p = Path(v) if v and Path(v).exists() else VOICES / f"{v or 'gremlin'}.md"
    return p.read_text()


def audit_full(path):
    doc = Path(path).read_text()
    for _ in range(2):
        m = re.search(r"\{.*\}", claude(AUDIT.format(doc=doc)), re.S)
        if not m:
            continue
        try:
            j = json.loads(m.group())
            return {"jokes": j.get("jokes", []), "sections": j.get("sections", [])}
        except Exception:
            continue
    raise RuntimeError("audit returned no JSON")


def audit_brief(a):
    lines = [f"- {s['section']}: {s['density']}" for s in a.get("sections", [])]
    flagged = [f"- {j['verdict'].upper()} ({j['section']}): \"{j['quote']}\"" for j in a.get("jokes", [])
               if j.get("verdict") in ("gold", "cut")]
    return "Section density:\n" + ("\n".join(lines) or "- (no jokes found)") + \
        ("\nFlagged jokes:\n" + "\n".join(flagged) if flagged else "")


def print_audit(a):
    order = {"gold": 0, "receipt": 1, "sharpen": 2, "cut": 3, "keep": 4}
    counts = collections.Counter(j.get("verdict") for j in a["jokes"])
    print(f"{len(a['jokes'])} jokes already in the piece: " +
          ", ".join(f"{counts[k]} {k}" for k in ("gold", "keep", "sharpen", "receipt", "cut") if counts[k]))
    for j in sorted(a["jokes"], key=lambda j: order.get(j.get("verdict"), 9)):
        if j.get("verdict") == "keep":
            continue
        print(f"  {j['verdict'].upper():8} {j['section']}: \"{j['quote']}\"  ({j.get('why', '')})")
    dense = [s["section"] for s in a.get("sections", []) if s.get("density") in ("dense", "saturated")]
    if dense:
        print("  dense or saturated (the Ministry adds little here): " + "; ".join(dense))


def translate(path, level=2, voice=None, audit_report=None):
    a = audit_report if audit_report is not None else audit_full(path)
    return claude(TRANSLATE.format(level=LEVELS[level], voice=load_voice(voice), audit=audit_brief(a),
                                   doc=Path(path).read_text())).strip() + "\n"


def silly_path_for(path):
    p = Path(path)
    return p.with_name(p.stem + ".silly.md")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ministry", description="The Ministry of Silly Docs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("translate", help="sillify a document")
    t.add_argument("file"); t.add_argument("--out"); t.add_argument("--voice", help="voice name in voices/ or a file (default gremlin)"); t.add_argument("--level", type=int, default=2, choices=[1, 2, 3])
    c = sub.add_parser("check", help="measure whether the silly version still says the same thing")
    c.add_argument("original"); c.add_argument("silly"); c.add_argument("--questions", type=int, default=20)
    c.add_argument("--json", help="write the full report here")
    au = sub.add_parser("audit", help="judge the jokes already in a document (keep, sharpen, cut, receipt)")
    au.add_argument("file"); au.add_argument("--json", help="write the full audit here")
    s = sub.add_parser("stamp", help="audit, translate, check, and stamp the result")
    s.add_argument("file"); s.add_argument("--out"); s.add_argument("--voice", help="voice name in voices/ or a file (default gremlin)"); s.add_argument("--level", type=int, default=2, choices=[1, 2, 3])
    s.add_argument("--questions", type=int, default=20); s.add_argument("--json")
    a = ap.parse_args(argv)

    if a.cmd == "audit":
        r = audit_full(a.file)
        if a.json:
            Path(a.json).write_text(json.dumps(r, indent=2))
        print_audit(r)
    elif a.cmd == "translate":
        out = Path(a.out) if a.out else silly_path_for(a.file)
        out.write_text(translate(a.file, a.level, a.voice)); print(out)
    elif a.cmd == "check":
        r = check(a.original, a.silly, a.questions, a.json)
        print_verdict(r)
        sys.exit(0 if r["verdict"]["approved"] else 1)
    elif a.cmd == "stamp":
        out = Path(a.out) if a.out else silly_path_for(a.file)
        au = audit_full(a.file)
        out.with_suffix(".audit.json").write_text(json.dumps(au, indent=2))
        print_audit(au)
        out.write_text(translate(a.file, a.level, a.voice, au))
        r = check(a.file, out, a.questions, a.json or str(out.with_suffix(".check.json")), gold_lines(au))
        out.write_text(stamp_text(r["verdict"]) + "\n\n" + out.read_text())
        print(out); print_verdict(r)
        sys.exit(0 if r["verdict"]["approved"] else 1)


if __name__ == "__main__":
    main()
