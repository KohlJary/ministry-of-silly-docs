---
name: ministry
description: Make a technical document (RFC, spec, design doc, README, API reference) funnier without changing what it says, and measure that it still says the same thing. Use when someone wants a doc sillified, punched up, made readable or fun, or asks for "the Ministry".
---

# The Ministry of Silly Docs

The rule: the zingers go into the prose, and every fact, number, requirement keyword, identifier, URL
and line of code survives. The joke rides on the meaning, never in place of it.

Run it from the plugin's own code (stdlib Python, models through `claude -p`):

    PYTHONPATH="${CLAUDE_PLUGIN_ROOT}/src" python3 -m ministry_of_silly_docs stamp FILE --level 2

`stamp` translates, checks and stamps. It writes `FILE.silly.md` (stamped) and `FILE.silly.check.json`
(the full report). The pieces also run on their own: `translate FILE`, `check ORIGINAL SILLY`.
`--voice NAME|FILE` swaps the humor (default `gremlin`; write your own as a Markdown file of rules).
`MINISTRY_MODEL` picks the model (default sonnet). A run makes about seven model calls; run it in
the background for long documents.

The check has three gates, and a translation is approved only if it passes all three:

1. **Invariants** (no model): RFC 2119 keywords used normatively match exactly; quoted mentions may be
   added, never dropped; every number, URL, inline code, code block and ID like `EMB-012` survives.
2. **Blind quiz**: one model writes questions from the original; a cold model answers them from the
   silly version alone, and again from the original. The silly score must be at least the original's.
3. **Smuggling audit**: any technical claim the silly version adds, contradicts or drops.

Then:

- Report the stamp line, then read the silly version yourself and quote the two or three best lines.
  Funny is the point; say what's funny.
- If it was returned, say which gate and why, quoting the line. Then judge: a gate can be wrong (a true,
  load-bearing joke that mentions a keyword is fine), and so can the translation. Fix whichever is wrong.
  Never edit the silly version by hand to pass a gate without re-running `check`.
- Don't overwrite the original. Don't publish the silly version anywhere without the author's say.
