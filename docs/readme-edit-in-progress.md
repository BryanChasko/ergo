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

## worked example: a sign animation job finished in 9 turns for $0.022

claim: one goodbye clip through 9 typed tool turns for $0.022 on
bedrock. section carries the full turn table; the figure is the
at-a-glance version.

![goodbye job as a strip of 9 frames, one per turn, each with the tool name and a one-word result](../assets/charts/ergo-goodbye-strip-1076x743.png)
_9 turns · 10 tool calls · $0.022 on bedrock_

working on: frame type runs small in the 9-frame grid at phone
widths; the t9 wave glyph reads as a glitch, not a wave; the t5
run_gate footnote sits crammed under the grid. plan: larger frames or
fewer frames, a real wave mark, footnote breathing room.

## aws self-hosted: ec2 or sagemaker ai

claim: three weight blocks against two gpu trays, fit and headroom
from the memory math table. section carries the precision and fit
tables; the figure is the at-a-glance version.

![three weight blocks set into two gpu trays, showing which fit and the headroom left in each](../assets/charts/ergo-weight-trays-1076x743.png)
_626 / 1170 / 2220 gb · trays 1128 / 1432 gb · math, not serving_

working on: the rim rails and rim labels add noise without meaning;
the floating short and free annotations sit close to the bar tops;
bar styling still differs from the billing ladder. plan: drop the
rails, seat annotations inside or below the bars, settle one bar
style with the ladder.
