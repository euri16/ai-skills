# Orchestrator Pattern

An agent forgets everything between sessions. This plugin puts the project's process and domain knowledge in small documents on disk (a map at the root, a README per folder, skills, state files), turns every correction into a lasting change the user approves, and moves the exact rules to scripts.

The guide explains the pattern and how to start in five steps: [English](docs/orchestrator-pattern.md), [Español](docs/orchestrator-pattern.es.md).

Install it from the [`euri16` marketplace](../../README.md#install).

| Skill | What it does |
|---|---|
| [`create-agents-map`](skills/create-agents-map) | Interviews you and writes the root `AGENTS.md` with the two rules; optionally a README per folder |
| [`capture-lesson`](skills/capture-lesson) | Turns a correction into an exact change in the right document, written after your approval |
| [`turn-task-into-skill`](skills/turn-task-into-skill) | Packages a repeated task as a minimal skill or an orchestrator with a state file |
| [`promote-rule-to-script`](skills/promote-rule-to-script) | Finds exact, repeated rules and proposes a script or a hook for each |
| [`review-stale-docs`](skills/review-stale-docs) | Compares documents and skills with the code, applies "the code wins" and proposes fixes and retirements |

Each skill works on its own and keeps its templates inside its folder.

## Requirements

Markdown files and the agent. `review-stale-docs` runs its mechanical check (`check-docs.py`) with Python 3.7 or later and the standard library; without Python it does that step by reading. No outside accounts.

## Changes and license

[`CHANGELOG.md`](CHANGELOG.md) lists what changed in each version. Licensed under the [Apache License 2.0](LICENSE).
