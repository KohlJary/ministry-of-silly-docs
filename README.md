# The Ministry of Silly Docs

> **APPROVED BY THE MINISTRY OF SILLY DOCS**  
> Invariants: intact · Quiz: 20/20 from the silly version (20/20 from the original) · Smuggled claims: 0

**Make technical documents funnier without making them wronger.** And then *prove it.*

It turns your boring ass papers into an sbemail. Every fact still checks out.

Every spec ever written could be funnier. Nobody does it, because the second a joke touches a
requirement, somebody downgrades a MUST to a SHOULD and a datacenter catches fire. So the Ministry
doesn't just sillify your doc. It checks the silly version against the original, three ways, and
stamps it. If the stamp says approved, a cold reader can learn the spec from the funny one and get
every answer right.

Here's RFC 1149 (IP over avian carriers), after the Ministry got to it:

> The bandwidth is limited to the leg length. Read that again. There is no firmware update for shin.

> An additional property is built-in worm detection and eradication. The detector is a beak. The
> eradicator is also the beak. Holy shit, that's elegant.

> Security is not generally a problem in normal operation, a sentence of such breathtaking calm that
> Greg has asked to have it framed.

And RFC 2119, the one that defines MUST:

> This word, or the terms "REQUIRED" or "SHALL", mean that the definition is an absolute requirement
> of the specification. Absolute. Not "absolute pending a quick sync." Three spellings, one brick wall.

Every word of the spec is still there. The jokes ride in the prose instead of bolted on as
footnotes, so you get the spec and the joke from the same sentence. Both runs, in full, with their
reports: [`runs/2026-12-27/`](https://github.com/KohlJary/ministry-of-silly-docs/tree/main/runs/2026-12-27).

## How it was born

> **Robert:** Give them a research library after the interview.  
> **Kohl:** Absolutely not. Clean room.  
> **Robert:** What?  
> **Kohl:** I will only accept an agent reading the RFC and sillifying it before delivering it to me.  
> **Greg:** You're proposing an intermediate translation layer specifically designed to reduce the  
> seriousness of technical documentation?
> **Kohl:** Yes.  
> **Maya:** Preserving all technical meaning?  
> **Kohl:** Obviously. I'm not a fucking animal.  
> **Elena:** So we'd need to evaluate semantic fidelity independently of stylistic transformation.  
> **Greg:** That's actually—  
> **Greg:** GODDAMNIT.  
> **Ian:** RFC-1149 remains the uncontaminated reference implementation.  
> **Natalie:** What do we call the translation agent?  
> **Linda:** The Ministry of Silly Docs.  
> **Robert:** This is going to become a package, isn't it?  
> **Ian:** I'm checking PyPI now.  

It became a package. (`ministry-of-silly-docs` was free. Ian checked.)

## Install

As a Claude Code plugin:

```
/plugin marketplace add KohlJary/ministry-of-silly-docs
/plugin install ministry-of-silly-docs@ministry-of-silly-docs
/silly docs/spec.md
```

Or the command line (stdlib Python; it drives models through [Claude Code](https://claude.com/claude-code)'s `claude -p`):

```
pip install ministry-of-silly-docs
ministry stamp spec.md            # translate + check + stamp → spec.silly.md
ministry translate spec.md --level 3
ministry check spec.md spec.silly.md
```

Levels: **1** is a raised eyebrow, forwardable to your manager. **2** (default) gets a recurring cast
and running jokes. **3** is Full Ministry.

## The audit comes first

Before the Ministry adds a single joke, `ministry audit` judges the ones already in the piece: **gold**
(load-bearing and quotable, locked verbatim; the stamp fails if one goes missing), **keep**, **sharpen**,
**receipt** (a claim dressed as a joke: add a source, never an automatic cut), or **cut** (sits on no
claim). Its first job is protecting the gold, because a careful reader always wants to cut the boldest
line, and the boldest line is usually the point. The translator stays out of dense sections and never
stacks a joke on a joke. Cutting the author's jokes is the author's call; the audit only recommends.

## The three gates

Elena's requirement, implemented: fidelity is measured independently of style.

1. **Invariants** (no model, can't be sweet-talked). Every RFC 2119 keyword used as a requirement
   matches exactly: add a joke "you MUST laugh" and you're returned. Every number, URL, inline code,
   code block and requirement ID survives. Quoted *mentions* of a keyword ("MUST" is doing a lot of
   work here) may be added, never dropped. That's the use/mention distinction, and the Ministry
   learned it the honest way: its first RFC 2119 run got rejected for a joke pointing out that 2119's
   own keyword list forgets "NOT RECOMMENDED," which is true. The gate was wrong, the joke was
   right, and the gate got fixed.
2. **The blind quiz.** One model writes 20 questions from the original. A cold model answers them
   from the silly version alone, and again from the original. Silly has to score at least as well.
3. **The smuggling audit.** Any technical claim the silly version adds, contradicts or drops. Obvious
   jokes are fine. "Default timeout is 30s (probably)" when the spec says no such thing is not.

All three pass, you get the stamp. Anything fails, you get Form 27B/6 and the line that failed.

## Voices

The humor is a swappable Markdown file of rules. The default, [`gremlin`](https://github.com/KohlJary/ministry-of-silly-docs/blob/main/src/ministry_of_silly_docs/voices/gremlin.md),
is the house register: the joke is load-bearing (delete it and an argument should go with it), the
savage part is that it's accurate, wonder is allowed out loud, swearing is a register and not a rule,
and nobody gets punched down. Greg, the respectable sanded-down voice that protects itself instead
of helping anyone, shows up occasionally to say the cautious thing. Write your own voice and pass
`--voice yours.md`.

## Known issues

- The quiz and the audit are models grading models. The invariants gate is the only part that can't
  be charmed; that's why it exists.
- 20 questions is a sample, not a proof. A 50-page spec deserves `--questions 60`.
- Two RFCs is a demo, not a benchmark. The next run is a real design doc with real code blocks.
- RFC 1149 was already silly. It is the uncontaminated reference implementation, and it scored 20/20.

## Credits

The fixtures are [RFC 1149](https://www.rfc-editor.org/rfc/rfc1149) (D. Waitzman, 1990) and
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) (S. Bradner, 1997), reproduced as published by
the IETF. The silly versions are commentary on them. All credit for the bird goes to Waitzman.

[Hippocratic License 3.0](https://github.com/KohlJary/ministry-of-silly-docs/blob/main/LICENSE.md). Part of [Kohl's house](https://github.com/KohlJary).
*praise recess.* ☉ ⊖
