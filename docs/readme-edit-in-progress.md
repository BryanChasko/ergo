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

## the model: 1.1 trillion parameters, 55 billion at work per token

claim: one token lights 8 of 256 experts while the full weights stay
resident. section carries the size table; the figure is the
at-a-glance version.

![mixture of experts: one token through a router, 8 of 256 blocks lit plus 1 always-on](../assets/charts/ergo-moe-1076x743.png)
_one token in | 8 of 256 lit | 1 shared always on | 247 dark in memory_

working on (less urgent): the "nothing billed here" foot confuses.
plan: say what it means, that routing carries no per-expert charge
and the per-token price covers it.
