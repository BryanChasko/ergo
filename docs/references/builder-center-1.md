# aws builder center posts, part 1

Read on 2026-12-10. These are community posts by individual builders, not aws documentation. Facts below come from the posts and are unverified unless the README already states them.

### What is an open weight model (and how is it different from open source)?

- url: https://builder.aws.com/content/3McMf0C8HbpY1xRmtdoBiTJZU1n/what-is-an-open-weight-model-and-how-is-it-different-from-open-source
- type: aws builder center community post
- author and date: Brooke Jamieson
- summary: A general explainer on open weight models. The author says the weights are free to download while the training data usually stays private, so open weight is not the same as open source. The post does not name amazon ergo, and it covers other vendors' models only.
- ergo facts: none stated. the post does not mention amazon ergo.
- status: read

### Amazon Ergo

- url: https://builder.aws.com/content/3MzA629kZYIj2ngCggYqxRPd11k/amazon-ergo
- type: aws builder center community post
- author and date: Enrique Aguilar Martinez
- summary: An overview of amazon ergo as an open-weight model for programming and agents, presented on December 1, 2026. The post says the model is large, runs on aws trainium, and is sized for enterprise servers rather than laptops. It also notes that the license has restrictions and that some vendor figures may change at launch.
- ergo facts:
  - 1.1 trillion total parameters, mixture-of-experts, not all active at once.
  - advertised context window of up to 1 million tokens.
  - deployment on amazon bedrock, hugging face, vllm, or sglang.
  - standard mode above 400 tokens per second per amazon; an independent estimate puts it near 277 tokens per second.
  - ergo turbo up to 2,200 tokens per second, more than 5 times the standard speed.
  - amazon internal programming tests: an average of 14 minutes and about $40 per task.
  - one independent evaluator estimated about 139,000 reasoning tokens per task.
  - self-hosting the quantized version needs at least 650 to 700 gb of memory and 1 to 1.5 tb of fast temporary storage.
  - an ec2 g-family instance cannot hold the full model; p instances cost tens of dollars per hour.
  - hugging face download of the mxfp4 weights, repository Amazon-FMR/Ergo.
  - organizations above a revenue threshold may need a separate agreement with amazon.
- differs from README.md:
  - README.md line 3 and line 146: a finished agent job costs 2 to 9 cents. this post reports about $40 per task on amazon's internal programming tests. the benchmarks differ, so the two are not the same measure.
- status: read

### AWS Ergo and Ergo Turbo, Amazon Bedrock, Trainium 3 SR, Bedrock Gateway, OpenAI GPT-6 Cyber

- url: https://builder.aws.com/content/3MudANACdNrBHSQFsKznNdAZTqS/aws-ergo-and-ergo-turbo-amazon-bedrock-trainium-3-sr-bedrock-gateway-openai-gpt-6-cyber
- type: aws builder center community post
- author and date: Anonymous
- summary: A launch roundup covering ergo, ergo turbo, trainium 3 sr, and several unrelated aws and openai items. The ergo part says the model is open weights, available on hugging face, through vllm and sglang containers, and on sagemaker ai and amazon bedrock. Only the ergo parts are kept here.
- ergo facts:
  - standard ergo on amazon bedrock, running on trainium 3: 400 tokens per second.
  - standard price: $1 per million input tokens and $3 per million output tokens.
  - ergo turbo in limited preview on trainium 3 sr: 2,200 tokens per second, more than 5 times standard.
  - vendor-reported result on a private holdback benchmark: 50% faster at 10% lower cost than the comparison model named in the post.
- differs from README.md:
  - the post gives $1 and $3 per million tokens with no inference profile named. README.md line 140 gives the us profile at $1.10 input and $3.30 output.
- status: read

### Meet Ergo: AWS's new teammate for builders

- url: https://builder.aws.com/content/3N1JUaSvlP5Uhgsrkb9ooPPzRkt/meet-ergo-awss-new-teammate-for-builders
- type: aws builder center community post
- author and date: Karan Prajapati
- summary: A beginner-oriented piece that presents ergo as a coding and multi-step agent model for builders. It suggests starting with one small task, such as a flaky test, and reviewing the output like a new teammate's work. It also warns that the performance claims are mostly amazon's own.
- ergo facts:
  - launched on December 1, 2026.
  - about 1 million tokens of input at once; text only.
  - smallest weight download is over 600 gb.
  - global profile on amazon bedrock: $1 per million input tokens and $3 per million output tokens.
  - runs on trainium3; the post says over 400 tokens per second.
  - bedrock routes ergo requests across regions, so data rules need checking first.
- differs from README.md: none. the global profile price matches README.md line 139.
- status: read

### Enhance AgentCore Workflows with Amazon Ergo on Bedrock

- url: https://builder.aws.com/content/3MznmwGcNe06PhVKD79Mkdf6iKz/enhance-agentcore-workflows-with-amazon-ergo-on-bedrock
- type: aws builder center community post
- author and date: GibzB
- summary: A short note that the amazon bedrock agentcore harness now works with ergo. A developer can set the model as the default harness or switch to it during a session while keeping context. The fetched text is short and has no numbers.
- ergo facts:
  - the agentcore harness accepts `amazon.ergo-1.0` as the model for the harness, as a default or as a mid-session switch.
- differs from README.md:
  - README.md line 241 says on-demand calls must name the us or global inference profile, not the plain model id. this post names the plain id for the harness. the harness may resolve the id itself, which this post does not show.
- status: read

### Day 26-Build an Amazon Ergo Agent on Bedrock

- url: https://builder.aws.com/content/3MvCV68zppRHrXlxabgu0QH4yec/day-26-build-an-amazon-ergo-agent-on-bedrock
- type: aws builder center community post
- author and date: Jyothish Nalinakshan
- summary: A tutorial that builds an ergo agent in python with boto3 and the converse api, using a local test tool to compare two counter designs. It covers which ergo features are generally available and which are in preview, and how to call the model through an inference profile. The post's example numbers are synthetic.
- ergo facts:
  - standard ergo is generally available on amazon bedrock; turbo is in limited preview with pricing not yet announced.
  - standard inference above 400 output tokens per second; turbo up to 2,200 output tokens per second.
  - the mxfp4 weight download alone is 626 gb, per amazon's repository.
  - text in and text out; the model cannot read screenshots or diagrams.
  - bedrock supports converse, invokemodel, responses, and chat completions; client-side tool use is supported.
  - standard rates: global cross-region $1.00 input and $3.00 output per million tokens; us geography cross-region $1.10 and $3.30.
  - the base id `amazon.ergo-1.0` is not directly invokable; use `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0`.
  - the model always reasons, and reasoning uses part of the output allowance. aws recommends a maxTokens of at least 8,192. disabling reasoning with an effort of none is not supported.
  - prompt caching has separate charges.
- differs from README.md:
  - README.md line 74: `maxTokens` of 8,192 and 16,384 were cut off mid-task on long code or report jobs. this post recommends at least 8,192 as a floor for a general call.
- status: read

### Amazon Ergo Benchmark by playing RuneScape: rank top 27

- url: https://builder.aws.com/content/3MwKrNOX9uT4aq2zyV8pTuR9bkz/amazon-ergo-benchmark-by-playing-runescape-rank-top-27
- type: aws builder center community post
- author and date: Alvaro
- summary: The author ran ergo on a game-agent benchmark, RuneBench, through the Strands agent framework on one ec2 instance. Ergo ranked 27th of 114 models at low spend. The post says ergo does well on tight loop tasks and poorly on travel and combat.
- ergo facts:
  - ranked 27th of 114 models on RuneBench, with a score of 5.93.
  - total spend $11.34 across the run; $0.71 average per trial.
  - three trials ran at a time, about 3 hours total, on one ec2 instance.
  - 164.0 million of 167.2 million input tokens (98%) were cache reads, billed at $0.03 per million instead of $1.
  - ran through strands, so the author calls the result independent, not an official entry.
- differs from README.md: none.
- status: read

### Ergo, GPT-6 Cyber, and Agents on a Leash

- url: https://builder.aws.com/content/3MwftlmrLfUmGE1XeFzjACfnH6k/ergo-gpt-6-cyber-and-agents-on-a-leash
- type: aws builder center community post
- author and date: Jimmy Morin
- summary: A re:Invent keynote recap. It describes ergo as amazon's first in-house open-weight model for agentic coding and knowledge work, and says amazon's own tests place it above the open-weight models it tried. The post calls the pricing introductory and says turbo is preview only.
- ergo facts:
  - about 1.1 trillion parameters.
  - generally available on amazon bedrock at $1 per million input tokens and $3 per million output tokens; the post calls this introductory pricing.
  - ergo turbo in limited preview at 2,200 tokens per second on trainium3 and trainium3sr.
  - amazon's tests: beats every open-weight model tried and the prior generation of closed models; trails the newest closed models.
- differs from README.md:
  - README.md line 140: the us profile is $1.10 input and $3.30 output. this post gives $1 and $3 without naming a profile.
- status: read

### Amazon Ergo: Is AI Changing How Developers Write Code?

- url: https://builder.aws.com/content/3MwkuvhoI12W7BJA4kz5Uqsd6Y6/amazon-ergo-is-ai-changing-how-developers-write-code
- type: aws builder center community post
- author and date: Panchal Dhairya
- summary: An overview of ergo as an open-weights model built for agentic software engineering, with a note on how a coding agent can inspect code, find an error, and run tests. The post covers the trainium3 speed, the turbo preview, and the bedrock privacy terms.
- ergo facts:
  - developed by amazon frontier model research.
  - standard ergo on bedrock runs on trainium3 at more than 400 output tokens per second.
  - ergo turbo in limited preview at up to 2,200 output tokens per second on trainium3 and trainium3sr.
  - bedrock pricing is listed in the post, but the values are not in the fetched text.
  - zero data retention for prompts and outputs on bedrock.
- differs from README.md: none.
- status: read

### Amazon Ergo: Architecture, Performance and Deployment for AI Agents

- url: https://builder.aws.com/content/3MxExoNf9IEFIWos8metBNfCnef/amazon-ergo-architecture-performance-and-deployment-for-ai-agents
- type: aws builder center community post
- author and date: Blair
- summary: A technical review of ergo's mixture-of-experts design, its benchmark claims, deployment routes, and cost. It recommends measuring cost per completed task rather than price per token. It also lists the bedrock privacy terms and the cross-region profiles.
- ergo facts:
  - mixture-of-experts transformer; 1 million token context window.
  - works with kiro, opencode, codex, and claude code; claude code needs a litellm proxy.
  - amazon's internal ai software engineering evaluation: an average of 14.3 minutes and $1.41 per task.
  - more than 400 output tokens per second on bedrock with trainium3.
  - global cross-region inference: cache reads $0.03 per million tokens, cache writes $1.25 per million tokens.
  - available through us geo and global cross-region inference profiles; in-region inference is not supported.
  - bedrock documents zero data retention and zero operator access; prompts are not used for training.
  - sagemaker ai supports fine-tuning with recipes or custom configs.
  - weights on hugging face under the amazon ergo open-weights license.
- differs from README.md:
  - README.md lines 3 and 146: a finished agent job costs 2 to 9 cents. this post reports $1.41 per task on amazon's internal evaluation. the benchmarks differ.
- status: read

### Building Agentic Coding Workflows with Amazon Ergo on Amazon Bedrock

- url: https://builder.aws.com/content/3MtA1TTFK90JSnx2ccux4iaNXTT/building-agentic-coding-workflows-with-amazon-ergo-on-amazon-bedrock
- type: aws builder center community post
- author and date: ALBERT GEORGE
- summary: The article's intro describes ergo as an open-weight model for agentic coding with a 1 million token context window, available on amazon bedrock. The fetched text ends after the intro, so the setup steps and results are not in this read.
- ergo facts:
  - 1 million token context window.
  - open weights; available through amazon bedrock.
- differs from README.md: none.
- status: read (rendered text ends after the introduction)

### Amazon Ergo: What AWS's New AI Model Means for Developers

- url: https://builder.aws.com/content/3Mzg0scy5xnpc9jHpJUh2aaqdwu/amazon-ergo-what-awss-new-ai-model-means-for-developers
- type: aws builder center community post
- author and date: Jeni Patel
- summary: A developer-focused overview of ergo as an open-weights model for software engineering. It covers the mixture-of-experts design, the large context window, and the speed and cost measurements. It says developers should price a completed task, not a token.
- ergo facts:
  - mixture-of-experts transformer; 1 million token context.
  - more than 400 output tokens per second on amazon bedrock on trainium3.
  - amazon's internal ai software engineering benchmark: an average of 14.3 minutes and $1.41 per task.
  - bedrock inference uses zero data retention; prompts and outputs are not used to train models.
  - available through amazon bedrock and kiro; weights released under the amazon ergo open-weights license.
- differs from README.md:
  - README.md lines 3 and 146: a finished agent job costs 2 to 9 cents. this post reports $1.41 per task on amazon's internal evaluation. the benchmarks differ.
- status: read

### Amazon Ergo: The AI Engineer You Can Download and Run Yourself

- url: https://builder.aws.com/content/3N0znYE3PvX5evQyF6oOH4SapbD/amazon-ergo-the-ai-engineer-you-can-download-and-run-yourself
- type: aws builder center community post
- author and date: cloud-messenger
- summary: An explainer that calls ergo an open-weight model for coding and agent work, available on amazon bedrock and downloadable for self-hosting. The post lists the parameter count, the active parameters, the speed, and the bedrock price.
- ergo facts:
  - announced at re:Invent 2026 on December 1, 2026.
  - 1.1 trillion parameters, 55 billion active per token; mixture-of-experts.
  - 1 million token context window.
  - more than 400 tokens per second on amazon bedrock, on trainium3.
  - $1 per million input tokens and $3 per million output tokens on bedrock.
  - ergo turbo in limited preview at 2,200 tokens per second.
- differs from README.md:
  - README.md line 140: the us profile is $1.10 input and $3.30 output. this post gives $1 and $3 on bedrock without naming a profile.
- status: read

### Amazon Ergo en mi N1 de guardia: lo medido contra Claude

- url: https://builder.aws.com/content/3N86ftmnu4rNvqRbD7LHR2VDO1k/amazon-ergo-en-mi-n1-de-guardia-lo-medido-contra-claude
- type: aws builder center community post
- author and date: Julian Castaño
- summary: The author (in spanish) swapped claude sonnet 4.6 for ergo-1.0 in an on-call diagnosis lambda that reads cloudwatch alarm context and proposes a rollback. Ergo found the right rollback in every production failure and flagged both simulated false alarms without inventing a cause. The main cost was a token cap that was too low, since ergo always reasons.
- ergo facts:
  - 16 measured model calls across three runs cost $0.28 on amazon bedrock, plus cents of lambda and cloudwatch.
  - a 2,000 token output cap returned empty text; the model spent the budget on reasoning. raising the cap to 16,000 fixed it.
  - ergo ignored the `thinking: disabled` field and kept reasoning.
  - 11 of 11 rollback decisions right across 12 production failures; 2 of 2 false alarms reported as SEV4 with no command.
  - latency up to 20 seconds per call.
  - implicit prompt caching applies: input showed 4 tokens plus 2,500 to 3,500 cache-write tokens; cache writes priced at $1.375 per million on the us profile, as the post states; cache reads were 0.
  - only the us and global inference profiles exist; there is no single-region inference.
  - no amazon bedrock marketplace agreement was needed; the account showed available at once.
- differs from README.md:
  - README.md line 74: `maxTokens` of 16,384 was cut off mid-task on long code or report jobs. this post's diagnosis job finished at a 16,000 cap. the job types differ.
- status: read

### Amazon introduces Ergo: A New Open-Weight AI Model for Agentic Reasoning

- url: https://builder.aws.com/content/3MvWq9WpsmJFHt1LxKgLYmLUQIQ/amazon-introduces-ergo-a-new-open-weight-ai-model-for-agentic-reasoning
- type: aws builder center community post
- author and date: Ved Vyas
- summary: A launch summary of ergo as an open-weight model for software engineering and enterprise agent work, announced on December 1, 2026. It covers the architecture, the open-weight access, the trainium speeds, and the bedrock price.
- ergo facts:
  - announced December 1, 2026 at re:Invent.
  - 1.1 trillion total parameters, about 55 billion active per token; mixture-of-experts transformer.
  - up to 2,200 tokens per second on trainium3sr with turbo; more than 400 tokens per second on trainium3 on bedrock.
  - amazon bedrock price reported at $1 per million input tokens and $3 per million output tokens.
  - customizable with amazon sagemaker ai.
- differs from README.md:
  - README.md line 140: the us profile is $1.10 input and $3.30 output. this post gives $1 and $3 without naming a profile.
- status: read

### Amazon Ergo: How AWS Is Advancing High-Speed Inference for Agentic AI

- url: https://builder.aws.com/content/3Mzk3oc7rXFRmDWh8RwjW11g27a/amazon-ergo-how-aws-is-advancing-high-speed-inference-for-agentic-ai
- type: aws builder center community post
- author and date: M.Hajmal Irfan
- summary: An explainer on ergo's architecture and the trainium3sr accelerator for the decode phase of inference. It lists the parameter counts, context window, and output limit, plus the standard and turbo speeds and the bedrock price.
- ergo facts:
  - 1.1 trillion total parameters; 55 billion active per token; 1 million token context window; up to 128,000 output tokens.
  - standard inference above 400 tokens per second; turbo up to 2,200 tokens per second.
  - the post's pricing table lists $1 per million input tokens and $3 per million output tokens; turbo pricing is not yet announced.
- differs from README.md:
  - README.md line 140: the us profile is $1.10 input and $3.30 output. this post gives $1 and $3 without naming a profile.
- status: read
