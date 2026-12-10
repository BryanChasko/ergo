# ergo blog plan

story told in [readme](../README.md). numbers and plans in this file feed the readme sections.

status: proposed
date: 2026-12-02
owner: ergo-lab

## assignment

working title: What a developer task costs on Amazon Ergo

reader: a developer comfortable with aws basics who has not seen this project.

thesis: the model is one line item. the developer workflow around it determines cost per accepted change.

this is a plan, not a draft. no result numbers, code excerpts, or visual assets are final until the study runs. no images are created in this plan.

## voice and shape

the public post follows `WRITING.md` and `BRAND.md` from the writing workspace. the internal source files are `/home/bryanchasko/writing/WRITING.md` and `/home/bryanchasko/writing/BRAND.md`.

- use "i" for bryan's decisions and experience. use "you" for procedures. use "we" only for a named team decision.
- open with a concrete result, then the thesis. showcase before spec.
- use claim headings. a reader who sees only headings and captions gets the argument.
- use present tense for how the system works and past tense for what happened.
- keep one idea per sentence. name the subject. cut filler and puffery.
- let prose carry the argument. code appears only when it proves a claim.
- use at most one code block per section, five lines or fewer, verbatim from source, with a bold figure title and a `Notice:` line. full versions go in an appendix.
- use one visual per header. the visual concept and caption are todos until the evidence exists.
- use sentence case on the public surface, full sentences with periods, plain ascii, no emoji, and no em-dashes.
- name aws services in full on first mention. replace private projects, account ids, secrets, and private paths with generic descriptions in public text. use generic descriptions such as "a python cli", "a typescript documentation site", and "a rust and python web app".
- end with one concrete next step. no summary paragraph.

## outline and visual todos

each visual todo is a concept only. no image file is created. the art director turns the approved concepts into scene sheets later.

| section                                                      | claim and code                                                                                                                                 | visual todo                                                                                                                             | caption and alt text                                                                                                                                                      |
| ------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A failing test sets the budget                               | open with one qualified task, its failing verifier, and the cost of reaching a pass. use a three-line test excerpt from the qualified fixture. | three-panel strip: failing test, agent loop, passing verifier. setup is the task, turn is the retry, payoff is the verifier.            | caption: a task becomes a cost only after the verifier runs. alt: a failing test moves through an agent loop to a passing verifier.                                       |
| The model is one line in the developer loop                  | show task, context, model, tools, verifier, and ledger as separate choices. use a five-line result-row excerpt.                                | architecture figure with the model in the center and context, tools, verifier, and ledger around it. charcoal frame and orange keyline. | caption: the model is one component in a measured developer loop. alt: an ergo model call sits between task context, tools, verification, and a cost ledger.              |
| Open weights separate the model from the endpoint            | compare bedrock, sagemaker endpoints, and ec2 using the same weights. use a three-line config excerpt for experts and context.                 | split path from one weight artifact to bedrock, sagemaker, and ec2, with the operational boundary marked.                               | caption: the same weights can sit behind different operating models. alt: one ergo weight artifact branches to three serving paths with different operational boundaries. |
| Retrieval changes the bill before training changes the model | show baseline, prompt-optimized, lexical, vector, and random arms. use a four-line context-artifact excerpt.                                   | paired bars for pass rate and cost per passed task by context arm. lavender ticks, orange for the selected arm.                         | caption: context changes both quality and cost per passed task. alt: bars compare five context arms on pass rate and cost per passed task.                                |
| The agent loop hides in the retry budget                     | show calls per task, retry attempts, and where repair helps. use a three-line heuristic-card excerpt.                                          | retry funnel from initial attempt to verifier failure, repair, and pass, with cost at each step.                                        | caption: retries only pay when the verifier identifies a correctable defect. alt: a funnel shows how many tasks pass, fail, and recover after repair.                     |
| Long context is a budget, not a feature checkbox             | show 100k, 250k, 500k, and 1m results with evidence at different positions. use a five-line long-context result excerpt.                       | line figure for context size against pass rate and latency, with markers for evidence position.                                         | caption: the useful context range is smaller than the advertised maximum. alt: pass rate and latency change as context grows and evidence moves position.                 |
| The official LoRA recipe is not a weekend experiment         | show the 4-node topology, 16k sequence, 2 epochs, and hourly cost. use a five-line recipe excerpt with elisions.                               | topology figure with four nodes and a cost timeline that runs past the 100-dollar line.                                                 | caption: the official recipe needs a multi-node budget before it produces a useful adapter. alt: four gpu nodes connect to a cost timeline that exceeds the study budget. |
| A team can start with a 10-task evaluation                   | give the reader a first step: choose tasks, prove base failure and reference pass, then run paired arms. use a four-line command excerpt.      | checklist figure with qualification, freeze, run, measure, and teardown.                                                                | caption: a small qualified task set beats a large unmeasured prompt sweep. alt: a five-step checklist shows how a team starts a measured evaluation.                      |

## evidence register

every claim in the draft links to one of these sources:

| claim type                   | source                                           |
| ---------------------------- | ------------------------------------------------ |
| pass rate and cost           | `runs/<run-id>/results.jsonl` and `ledger.json`  |
| calls, tokens, and latency   | result rows and traces                           |
| retrieval effect             | context-arm rows and context hashes              |
| retry behavior               | repair rows and heuristic cards                  |
| long-context behavior        | long-context rows and evidence-position metadata |
| recipe topology and sequence | official aws recipe files                        |
| model architecture           | `config.json` and `generation_config.json`       |
| hosting and training rates   | public aws price files and offer files           |
| visual concept               | scene sheet and the rows it summarizes           |

numbers stay out of the draft until the rows exist. a missing row means the claim is cut or marked unverified.

## production dispatch

| stage         | owner                                  | output                                                        |
| ------------- | -------------------------------------- | ------------------------------------------------------------- |
| evidence pack | build lead                             | metrics, ledger, heuristics, samples, charts, source register |
| scene sheets  | art director                           | one scene sheet per visual todo, no rendering                 |
| draft         | copy agent                             | article in the writing repo with figure placeholders          |
| fact review   | `core/scout-repo` or semantic reviewer | claim-by-claim findings against the evidence register         |
| style review  | copy reviewer                          | `WRITING.md` checklist results                                |
| display check | display checker                        | preview pass/fail for text, figures, and links                |
| git and merge | build lead                             | branch, commit, pr, and merge after review                    |

the art director and copy agent work in parallel after the evidence pack is frozen. the critic and compositor are not dispatched in this phase.

## reader test

- read only the headings and captions. the argument must hold.
- read one random sentence alone. it must name its subject.
- skip every code block. the argument must still hold.
- check every number against one source row.
- confirm every visual todo has a caption and alt text.
- confirm the ending gives one concrete next step.

## not in scope

- rendering, compositing, or motion.
- publishing before the study and review pass.
- private project names or private code in the public post.
- claims from a single run beyond the measured evidence.
