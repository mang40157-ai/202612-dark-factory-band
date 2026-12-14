# The factory

A dark factory is a room where the work moves without a human steering it. A person posts one job
message per stage; from there three agent seats plan, build and check each other until either the stage
is accepted or the room reports why it stopped. This file describes how this factory is wired: the
seats, the path a stage takes, the rules for handing work over, and how the line stops and rolls back.

## Seats

Three seats, two vendors. The seat that checks the work is never the seat that wrote it.

| Seat | Runtime | Model | Owns |
|---|---|---|---|
| Architect | Claude Code | Claude Opus class | Turns a job into ordered stages and an acceptance ledger; accepts or rejects a stage |
| Builder | Claude Code | Claude Sonnet class | Implements one stage folder, runs its own tests, commits |
| Verifier | Codex | runtime default (GPT class) | Writes acceptance tests from the specification before reading the code; issues one verdict |

Each seat has a standing instruction in `mandates/` (architect.md, builder.md, verifier.md). The mandates
are deliberately task-agnostic: no endpoint, field name, status code or product vocabulary from the
event's task appears in them. The task itself travels only inside the per-stage job message, which is
also the only human message a stage receives.

## Path of a stage

1. **Job.** A person posts one job message for the stage: the full specification, the stage goal, the
   work path, the allowed scope and the container condition. One message, no follow-ups.
2. **Plan.** The Architect restates the job as a list of ends, writes them into an acceptance ledger
   (rows, each with a verification command and an evidence path), and hands the Builder the goal, the
   specification, the ledger and the work path. Every row must quote the specification sentence it was
   derived from, so that a row cannot be invented to make later work look done.
3. **Build.** The Builder implements only inside the assigned stage folder, keeps the tree clean,
   commits, builds and starts the container itself, and hands over the commit identifier with the
   commands and their output.
4. **Check.** The Verifier first certifies the ledger itself — every row tied to a specification
   sentence, every row runnable — and rejects the stage if a row is unanchored. Then, before reading the
   implementation, it writes tests derived from the specification and commits them on their own: that
   test commit's hash and timestamp must precede the implementation commit, and both go into the
   handoff, so the order can be checked afterwards instead of trusted. It deliberately plants one
   expected defect in its own tests to show they can fail, runs them against the committed work, and
   issues exactly one verdict: accepted, rejected, or undecidable.
5. **Gate.** The Architect accepts only when the verdict cites a ledger row number and a reproduction
   command. Anything else goes back to the Builder with the failing row named.

A stage is finished when its ledger rows pass in a clean container and its evidence files exist in the
repository. The next stage is not opened before that.

## Handoff rules

- Every handoff carries the same five fields: goal, scope of change, verification performed with actual
  output, open items, and the single next action for one named seat.
- A handoff into checking names two commits: the test commit written from the specification and the
  implementation commit it is run against. The test commit is the earlier of the two, or the stage is
  sent back.
- The specification is quoted in full in each handoff. A seat reads only the messages addressed to it,
  so pointing at an earlier message is not a handoff.
- A refusal is a handoff too: it names what was missing or out of scope, on which line of the
  specification it stands, and what the sender should send instead.
- Nobody scores their own work. The Builder does not declare a stage complete because its own test is
  green, and the Verifier does not edit the code it judges — it writes what it saw as a rejection.
- Seats never ask the person to approve, confirm or answer a question during a run. When blocked they
  record the blocking point and the evidence and carry it into the final report.

## Rollback and stopping the line

- **Any mandatory criterion failing** means no advance to the next stage, and the tree returns to the
  last commit that passed. Work is not built on top of a red stage.
- **Five rejections on one stage** stop that stage for good; the room reports the stages that passed and
  leaves the rest closed.
- **The same cause fixed twice with the same failure** stops the loop. The seat reports the change, the
  repetition count and what is still broken instead of trying a third time.
- **A clean container failing to build or start** is a rejection on its own, whatever the code review
  said.
- **A silent seat** is recorded as such once; the work is not re-issued and the stage is not closed.
- **Missing recording of the run** stops the run at that point and it is re-run with recording on.

## Container and secret rules

- Each stage folder is self-contained: source, Dockerfile, RUN.md. `docker build` then run with no
  outbound network must leave a service up.
- Containers run as a non-root user and read configuration from the environment.
- Secrets are injected at run time only, through an environment file that stays outside the repository.
  No credential is written into the image, the source tree or any committed file; what is committed is
  the list of variable names with empty values.

## Evidence we keep

- `reports/` — the actual stdout of every ledger check, one file per row. A summary retyped by hand is
  not evidence.
- `room.json` — the room export of the session that produced the submission, so the handoffs and
  refusals can be read back.
- The stage folders themselves — each one runnable on its own, with RUN.md stating the commands and
  what a passing run looks like.
