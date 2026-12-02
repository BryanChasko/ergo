# moodle maintenance-agent pilot

status: deferred until the fixture and bounded real-task gates pass
date: 2026-12-02
owner: ergo-lab

## purpose

build a later purpose-built agent for `chrome-extension-moodle-uploader`. the agent maintains a chrome mv3 extension that turns csv files into moodle courses. it works from real project history, uses the project's own checks, and stays read-only until its output passes the same gate as a human change.

this is a hard stress test, not the hello-world pilot. the general pipeline must work on fixtures and bounded real tasks before this project is used to challenge it.

this pilot tests the larger theory: a smaller model with the right project context, skills, tools, and feedback can do useful maintenance work at lower cost and latency than a general model starting cold.

## prerequisites

do not extract moodle tasks, build the moodle skill pack, or modify the moodle repository until all conditions hold:

1. the fixture hello-world gate in [agent-toolbox-roadmap.md](agent-toolbox-roadmap.md) passes: task, corpus, retrieval, context artifact, prompt, model, parser, verifier, result row, and report.
2. a pinned small open-weight model and bedrock ergo complete the same fixture contract.
3. a bounded real-task controlled evaluation and agent pilot pass on tasks that already have verifiers.
4. a separate moodle extraction plan is reviewed.

the moodle history is a hard, long-running maintenance target. using it to debug the basic pipeline would confound pipeline defects with task difficulty.

## why this project

the repository already has the assets a purpose-built agent needs:

- `AGENTS.md` for repository rules.
- `docs/ARCHITECTURE.md`, `docs/DEVELOPMENT.md`, and the error, csv, and selector references.
- `npm test`, `npm run build`, `npm run lint`, `npm run typecheck`, and `npm run gate`.
- `npx jest --findRelatedTests <files>` for targeted checks.
- a moodle 5.0 fixture through `npm run fixture:up`.
- a release process with `npm run package` and a dry-run-first publish script.
- a detailed `STATUS.md` with real regressions, fixes, and open work.

the agent does not need to learn moodle or chrome extension development in general. it needs the conventions and failure modes of this repository.

## scope

### in scope

- csv parsing, classification, and mapping defects.
- mv3 service-worker, sidepanel, and content-script message defects.
- moodle dom selector and version-compatibility defects.
- unit and integration test repairs.
- targeted refactors with existing verifier coverage.
- draft release notes from merged changes.

### out of scope

- production moodle sites and real learner data.
- publishing the extension or changing the download site.
- version bumps and releases.
- broad rewrites without a gold task and verifier.
- browser or e2e runs unless the change crosses a process boundary.
- training a model in the first pass.

## gold tasks

build 30 tasks from merged pull requests, reverts, and documented regressions. split them 20 for development and 10 for held-out evaluation. split by pull request and time, not by random chunks from the same diff.

candidate sources from `STATUS.md`:

| source                               | task shape                                         |
| ------------------------------------ | -------------------------------------------------- |
| pr 1744, bare url fragments          | parser and label-boundary cases                    |
| pr 1741, resource link parsing       | markdown urls, parentheses, and pipe fragments     |
| pr 1739 and 1740, no-steps summaries | sidepanel and aggregate state agreement            |
| pr 1734, fake-timer save tests       | test repair without changing production behavior   |
| pr 1751, `inspectPage` command shape | service-worker and content-script message contract |
| the e2e timeout investigation        | diagnosis from logs, with no timeout increase      |

each task record contains:

```json
{
  "schema_version": 1,
  "task_id": "moodle-1744-bare-url-fragments",
  "source_pr": 1744,
  "base_sha": "<sha>",
  "prompt": "<task statement>",
  "gold_paths": ["<implementation path>"],
  "protected_paths": ["<test path>"],
  "verify": ["npx", "jest", "--findRelatedTests", "<changed files>"],
  "full_verify": ["npm", "run", "gate"],
  "process_boundary": false,
  "split": "development"
}
```

`gold_paths` is used only for retrieval scoring. it never enters the prompt. protected paths are hashed before and after the run.

## project skill pack

keep the always-loaded file small. add these skills with narrow descriptions and references:

| skill                   | job                                                                      | references                                              |
| ----------------------- | ------------------------------------------------------------------------ | ------------------------------------------------------- |
| `moodle-csv-pipeline`   | change parsing, classification, validation, and mapping                  | csv data structures, error codes, parser tests          |
| `moodle-mv3-runtime`    | change service-worker, sidepanel, and content-script messaging           | architecture, development guide, command-shape tests    |
| `moodle-dom-automation` | change selectors and dom actions                                         | selector map, moodle expectations, fixture pages        |
| `moodle-test-selection` | choose the smallest valid verifier                                       | package scripts, status test rule, related-test mapping |
| `moodle-release-gate`   | prepare a change for review without publishing                           | contributing guide, gate script, changelog              |
| `moodle-refiner`        | compare an agent draft with the accepted final and propose skill updates | prior accepted diffs and review comments                |

scripts handle deterministic work: task extraction, related-test selection, protected-file hashing, result collection, and report generation. the skill body holds judgment and gotchas, not shell pipelines.

## tools

the agent gets:

- repository read and search.
- edits inside a task worktree.
- `npx jest --findRelatedTests <files>`.
- `npm run build`, `npm run lint`, and `npm run typecheck`.
- `npm run gate` before a proposed pr.
- `tests/e2e/fixture-smoke.test.js` only when `process_boundary` is true.

the agent does not get publish commands, aws writes, production moodle urls, or permission to change protected tests.

## model arms

| arm           | model                                        | context                                   |
| ------------- | -------------------------------------------- | ----------------------------------------- |
| small         | pinned small open-weight model               | task prompt only                          |
| small-context | same small model                             | task prompt plus project context          |
| ergo          | `us.amazon.ergo-1.0`                         | task prompt only                          |
| ergo-context  | `us.amazon.ergo-1.0`                         | task prompt plus the same project context |
| cascade       | small-context first, ergo-context on failure | same context and verifier                 |

the small model is selected during preflight from the local runtime's available models. the exact tag, digest, license, quantization, and context window go into the manifest.

the cascade is scored from paired outputs: when small-context fails a task, use the ergo-context result for the same task and repetition. its cost includes both attempts. this avoids a second full matrix.

## context arms

- `none`: task prompt only.
- `skills`: the relevant project skill and its referenced docs.
- `retrieval`: top-k chunks from task-visible repository files.
- `skills-retrieval`: both.
- `random`: length-matched random chunks as a control.

the primary comparison is within each model. the context artifact and its hash are identical across models for a given task and arm. the random arm is a control and is never eligible to be the best development arm.

in this pilot, `retrieval` uses the retriever selected in the controlled evaluation, lexical or vector. `skills-retrieval` combines that retriever with the project skill. `small-context` and `ergo-context` mean the selected best development context arm, not a separate context type.

the matrix is staged to keep it bounded:

| stage                 | tasks | context arms                      | models      | repetitions | rows |
| --------------------- | ----- | --------------------------------- | ----------- | ----------- | ---- |
| development screen    | 20    | all five                          | small, ergo | 1           | 200  |
| held-out confirmation | 10    | none and the best development arm | small, ergo | 3           | 120  |

the best development arm is selected by pass rate, with cost per accepted change as the tie-break. the same arm is used for both models in held-out confirmation. the cascade adds no model calls because it reuses the paired small-context and ergo-context outputs.

## metrics

- pass at 1 on development and held-out tasks.
- protected-file changes.
- `npm run gate` result for proposed changes.
- human acceptance and review comments.
- escalation rate for the cascade.
- wall seconds and time to first valid patch.
- input, output, and cache tokens.
- cost per passed task in the controlled comparison.
- cost per accepted change in the agent loop. an accepted change passes the verifier and human review.
- retrieval recall at 6 for gold paths.
- regressions on the full unit suite.

## advance gate

advance to an agentic moodle workflow only when all conditions hold on held-out tasks:

1. the cascade or small-context arm has no more than one additional failed task compared with ergo-context.
2. the cascade or small-context arm lowers cost per accepted change by at least 30 percent. cost comparisons use the manifest's configured hourly rate for local compute and metered bedrock charges. if either rate is unknown, the cost gate is blocked.
3. no protected file changes and no new full-suite regressions.
4. every accepted change passes `npm run gate`.
5. the report includes every blocked and failed row.

if the small model does not clear the gate, keep it for narrower tasks or stop. do not fine-tune to hide a context or tooling defect.

## phases

### phase 1: task extraction, deferred

entry gate: the prerequisites above pass. no moodle task extraction happens in the hello-world phase.

- select 30 tasks and record their base shas and verifiers.
- prove each seed fails and each reference solution passes.
- write local tests for any task that lacks a usable verifier.

exit gate: all 30 task records validate, and no task leaks solution content into its prompt.

### phase 2: project pack

- write the six skills from existing docs and observed failures.
- build the corpus and context artifacts.
- add deterministic task, hash, and report scripts.

exit gate: context hashes are reproducible and the exclusion tests pass.

### phase 3: controlled comparison

- run the development screen, then the held-out confirmation in the staged matrix above.
- use one repetition for development screening and three for held-out confirmation.
- derive cascade results from paired outputs instead of running another matrix.
- keep the verifier independent of the model.

exit gate: the report reconciles every row and shows paired outcomes by task.

### phase 4: agent loop

- allow edits only in a task worktree.
- run targeted tests first, then `npm run gate` only for attempts that pass targeted checks and are candidates for acceptance.
- open a draft pr only after the gate passes and a person approves the diff.

exit gate: the advance gate above passes on held-out tasks.

### phase 5: customization candidate

- classify failures before creating training data.
- build a dataset from accepted diffs, review comments, and refiner pairs.
- test a supported small open-weight model through sagemaker ai customization.
- compare prompted, context-assisted, and tuned variants on the same held-out tasks.

exit gate: tuning beats the context-and-skills arm on cost per accepted change without a held-out regression.

## not done in this pilot

- no moodle gold-task extraction in the hello-world phase.
- no production moodle run.
- no extension publish, version bump, or aws write.
- no model training in the first pass.
- no changes to the moodle repository before the controlled result and a separate pr.
- no claim that a small model is generally better than ergo.
