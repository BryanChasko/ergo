# references

an archive of published sources on amazon ergo, read 2026-12-10, with what they add to the [readme](../../README.md). each source has its own entry (url, summary, facts with numbers, conflicts with the readme) in one of three files:

- [official sources](official.md): aws documentation, the aws product page, the amazon launch post, the aws news blog, partner posts from nvidia and palo alto networks, and the nova act user guide, sdk, and launch notice. 11 sources.
- [aws builder center posts, part 1](builder-center-1.md): 16 community posts.
- [aws builder center posts, part 2](builder-center-2.md): 15 community posts.

builder center posts are community writing, not aws documentation. when a post and an aws page disagree, the aws page wins. when either disagrees with a measured run in `runs/`, the run is reported next to the published figure.

to add a source: append an entry to the matching file in the same format, then update the findings below if it changes one.

## findings across sources

### prices: "$1 and $3" is the global profile

aws lists two cross-region inference profiles. `global.amazon.ergo-1.0` costs $1.00 per million input tokens and $3.00 per million output; `us.amazon.ergo-1.0` costs $1.10 and $3.30 ([model card](official.md#amazon-ergo-10---amazon-bedrock)). most community posts quote $1 and $3 without naming a profile, which is the global rate. standard, flex, and batch tiers are priced the same. in-region inference is not offered, which is why the plain catalog id `amazon.ergo-1.0` is not called directly.

### prompt caching is the largest cost lever after task size

cache reads cost $0.03 per million tokens on the global profile ($0.033 on us), and cache writes $1.25 ($1.375 on us), with a 30-minute ttl. two independent long runs show the effect: a game benchmark read 164.0 million of 167.2 million input tokens from cache, and a 12,795-commit visualization paid $0.32 for about 10.5 million input tokens that would cost $10.50 uncached ([part 1](builder-center-1.md), [part 2](builder-center-2.md)). an agent loop that resends the same prefix every turn benefits the most.

### reasoning cannot be turned off, and it eats small output budgets

the model card's chat completions sample accepts `reasoning_effort` from low to max, and says `none` returns http 400. one post found a `thinking: disabled` field ignored. reasoning comes back as redacted content and counts as output tokens.

small output caps fail the same way across independent tests: `maxTokens` 80 returned no text, a 2,000 cap returned empty text until raised to 16,000, and a 200,000-character report spent the whole 8,192-token budget reasoning with no answer. aws recommends keeping `max_completion_tokens` at or above 8,192. the readme's measured floors (1,024 for one tool call, 32,768 for long code) fit this pattern.

### speed: 400 tokens per second is amazon's figure

aws quotes over 400 output tokens per second on bedrock, served on aws trainium3. turbo mode on trainium3sr reaches about 2,200 tokens per second, in limited preview with no announced price. third-party measurements cited in community posts are lower: about 277 tokens per second in one estimate and a launch-week median near 111 on an external router. single calls in community tests took 8 to 20 seconds.

### architecture details beyond the headline numbers

nvidia's post gives the layout: 64 layers, with 3 of every 4 attending only to the last 512 tokens and the other 16 attending across the full context; 63 of 64 layers use the mixture of experts (256 routed, 8 chosen plus 1 shared per token); a draft model of about 3 billion parameters supports speculative decoding ([official](official.md)). sglang and vllm both serve ergo from launch.

### amazon's own per-task numbers measure a larger task

amazon reports 14.3 minutes and $1.41 per task on its internal ai software engineering evaluation. the readme's 2 to 9 cents per finished job comes from smaller bounded tasks, so the two numbers do not conflict.

### security: strong for open weights, not safe unattended

palo alto networks ranked ergo 1.0 first among open-weight models on secure code, with a 4.1% overall attack success rate. weak spots: credential leaks at 7.9%, installing packages that do not exist at 9.5%, and posting a live api key in an error-log upload in 27% of runs ([official](official.md)). a community test found a fake admin instruction ignored in 4 of 4 runs. these support reviewing every change before it merges.

### data handling and license

on bedrock, ergo runs with zero data retention and zero operator access: prompts and outputs are not stored or used for training. the weights are free under the amazon ergo open-weights license, commercial use included; a separate agreement applies only to model-as-a-service businesses above us$20 million in revenue over any 12 months ([product page](official.md#frontier-open-weight-model---amazon-ergo)).

### self-hosting needs more than the weight file

one community estimate puts the mxfp4 serving footprint at 650 to 700 gb of memory plus 1 to 1.5 tb of fast scratch storage, in line with the readme's 626 gb weights plus kv cache headroom.

### temperature is rejected on bedrock

a community healthcare sample sets `temperature` to 0.2. the logged run `runs/ergo-temperature-20261210-r1/` sent 0.2 and 1.0 on both profiles, and all 4 calls were rejected with a ValidationException saying the model does not support the field. the same call without it succeeded on both profiles.

### nova act bills agent time, not tokens

the aws price list api (service `NovaAct`, us-east-1) lists $4.75 per agent hour, billed per second, effective 2025-12-01. general availability was announced on 2025-12-02 ([official](official.md)). the logged check in `runs/nova-act-20261210-r1/` used 40.9 seconds of agent work for 2 verified form tasks, about $0.054.

## open conflicts

- **frontierswe v2.** the launch post says 31.5%; the aws service card says 32.0%.
- **knowledge cutoff.** may 2026 on the aws model card, june 2026 on the hugging face card.
