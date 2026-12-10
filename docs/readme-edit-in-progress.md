# readme edit in progress

staging page for readme figures that are not public-ready yet. nothing
here renders on the main readme until its figure ships back.

parity: each section below mirrors one live readme section by heading
and claim. the figure, alt text, and caption are the current drafts;
the working-on list names the font and layout changes in flight.

relation: the main [readme](../README.md) is the public surface. it
carries only figures that passed the figure gates at their last review.
this file carries the rest, plus what each one needs before it returns.
a figure leaves this file in the same pr that wires it back into the
readme. assets stay committed under `../assets/charts/` either way, so
no test or path changes ride along.

## opening: split work finishes, whole files stall

claim: splitting the readme into shards finishes while the whole file
stalls. section carries the cost contrast in the first paragraph; the
figure is the at-a-glance version.

![split vs unsplit: three numbered 220-line shards finishing in 5 turns each against one whole readme looping for 24 turns with zero words out](../assets/charts/ergo-split-1076x496.png)
_3 shards | 5 turns each | 3 files vs 24 turns | 0 words_

working on: the panel reads as a riddle without the section next to
it. plan: name the logged comparison in the figure or tighten the
claim so a cold reader gets it standing alone.

## the model: 1.1 trillion parameters, 55 billion at work per token

claim: one token lights 8 of 256 experts while the full weights stay
resident. section carries the size table; the figure is the
at-a-glance version.

![mixture of experts: one token through a router, 8 of 256 blocks lit plus 1 always-on](../assets/charts/ergo-moe-1076x743.png)
_one token in | 8 of 256 lit | 1 shared always on | 247 dark in memory_

working on (less urgent): the "nothing billed here" foot confuses.
plan: say what it means, that routing carries no per-expert charge
and the per-token price covers it.

## each turn is one tool call, and the budget decides

claim: a 256-token cap starves the tool call in 7 of 8 parallel runs
while 1024 seats it. section carries the measured token budget table;
the figure is the at-a-glance version.

![maxtokens budget at 256 and 1024 to scale: reasoning fills the small cap with no room for a tool call, the tall cap seats one](../assets/charts/ergo-maxtokens-budget-1076x743.png)
_256 chokes 7 of 8 | 1024 seats the call_

working on: the figure never says what chokes (reasoning spends the
whole reply budget, so the tool call never arrives) or what clears
(reasoning leaves room, so the tool call ships). plan: explain both
in the figure and add one logged example of each, the 256-starved
run and the 1024 floor run, named by run folder.

## worked example: a sign animation job finished in 9 turns for $0.022

claim: one goodbye clip through 9 typed tool turns for $0.022 on
bedrock. section carries the full turn table; the figure is the
at-a-glance version.

![goodbye job as a strip of 9 frames, one per turn, each with the tool name and a one-word result](../assets/charts/ergo-goodbye-strip-1076x743.png)
_9 turns | 10 tool calls | $0.022 on bedrock_

working on: frame type runs small in the 9-frame grid at phone
widths; the t9 wave glyph reads as a glitch, not a wave; the t5
run_gate footnote sits crammed under the grid. plan: verify the task
was a blender animation run and what the 9 turns built, then rework
with recorded frames from the goodbye pipeline, larger type, a legible wave
mark, footnote breathing room.

## aws self-hosted: ec2 or sagemaker ai

claim: three weight blocks against two gpu trays, fit and headroom
from the memory math table. section carries the precision and fit
tables; the figure is the at-a-glance version.

![three weight blocks set into two gpu trays, showing which fit and the headroom left in each](../assets/charts/ergo-weight-trays-1076x743.png)
_626 / 1170 / 2220 gb | trays 1128 / 1432 gb | math, not serving_

working on: cold readers ask what the two trays are and what "not
tested serving" means. plan: name the trays in plain words (two
rentable 8-gpu nodes), say the figure is memory math with zero
self-hosted runs behind it, drop the rim rails, seat annotations
inside or below the bars.

## aws self-hosted rental rates

claim: aws bills by the hour with idle included; self-hosting starts
at $63.296 an hour. section carries the rate table; the figure is
the at-a-glance version.

![hourly rent bars: sagemaker $72.80 and ec2 $63.30 per hour, two-hour smokes $145.59 and $126.59](../assets/charts/rental-hourly.png)
_idle bills every hour | published prices | zero self-hosted runs_

working on: "rent" is cute; these are aws bills. plan: retitle to
aws bills, name idle plainly, keep the zero-runs honesty.

## billing close: trainable sagemaker hyperpod lora

claim: per-use bedrock cents and kiro credits against hourly gpu
rent, owned hardware, and hyperpod training. section carries the
billing table; the figure is the at-a-glance ladder.

![billing ladder: bedrock cents and kiro credits per use above, hourly gpu rent, owned hardware, and hyperpod training per hour below](../assets/charts/ergo-billing-ladder-1076x743.png)
_cents per use | dollars per hour | units labeled_

working on: prices never name their currency on a page the whole
world reads. plan: state us dollars once and use it everywhere, drop
"published prices" filler where the price already shows, name the
source list (aws and kiro price lists, sagemaker docs) once in the
foot.
