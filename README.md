# 202612-dark-factory-band

Entry for the **Dark Factory Hackathon** by Starfield Labs and BAND (Dec 14–21, 2026, online).

The team builds a *dark factory*: three coding-agent seats in one BAND Desktop room that plan the work,
build it, verify each other's results and hand over a running service without a human steering the run.
The judging rule we design around is simple — **nobody scores their own work**. The architect accepts a
stage only when the verifier cites an acceptance-ledger row and a reproduction command.

- Event page: https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon
- Team: Team MangGyu (Starfield Labs `mang40157`)
- Builder: Mingyu Kim (@mang40157-ai)

## Status

| Phase | State |
|---|---|
| Registration | Done (Luma + Starfield Labs, 2026-12-13) |
| Task reveal | About 2 days before kick-off (kick-off Dec 15, 02:00 KST / Dec 14, 17:00 UTC) |
| Build window | Dec 15 02:00 – Dec 22 02:00 KST |
| Submission | Opens Dec 14, closes Dec 21 18:00 CET (Dec 22 02:00 KST) |

## How to read this repository

```
mandates/        one standing instruction per seat (architect, builder, verifier)
FACTORY.md       the factory itself: seats, models, handoff rules, failure handling, what we measured
room.json        export of the BAND room that produced the submission (added before submitting)
stage-N/         one folder per stage: source + Dockerfile + RUN.md, each runnable on its own
```

Each `stage-N/` folder is self-contained: `docker build` then run, **with no outbound network**, and the
service comes up. `RUN.md` in the folder lists the exact commands and what a passing run looks like.

## Mandates

A mandate is a seat's standing instruction — what it owns, how it picks up and passes on work, and when it
refuses. The three here are deliberately **task-agnostic**: no endpoints, field names, error codes or
product detail from this event's task. The task itself is pasted into the room as a single job message per
stage, which is also the only human message a stage gets.

| Seat | Runtime | Model | Job |
|---|---|---|---|
| Architect | Claude Code | Claude Opus class | Turn the job into ordered stages, write the acceptance ledger, accept or reject stages |
| Builder | Claude Code | Claude Sonnet class | Implement one stage folder, run its own tests, commit |
| Verifier | Codex | GPT class | Write acceptance tests from the spec before reading the code, run the clean build, give one verdict |

Two vendors on purpose: the seat that checks the work is never the seat that wrote it.

## License

MIT.
