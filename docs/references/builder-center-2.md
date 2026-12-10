# aws builder center posts, part 2

Read on 2026-12-10. These are community posts on aws builder center, not aws documentation.

### Open Weight Models Explained: What They Are and Why Amazon Ergo Matters

- url: https://builder.aws.com/content/3N0p8Vg3wylonExbqPoHln6UvPQ/open-weight-models-explained-what-they-are-and-why-amazon-ergo-matters
- type: aws builder center community post
- author and date: Mahmoud Khatib, published Dec 4, 2026
- summary: The post explains open weights with a small perceptron, then applies the idea to amazon ergo. It says ergo can be downloaded and self-hosted, or used on amazon bedrock, and that its license is custom. It lists the bedrock price and lists the limits of the benchmarks.
- ergo facts:
  - 1.1 trillion total parameters, about 55 billion active per token (mixture of experts).
  - 1 million token context window.
  - bedrock price: $1 per million input tokens, $3 per million output tokens.
  - weights can be served with vllm or sglang; fine-tuning on amazon sagemaker ai is offered.
  - license: amazon ergo open-weights license, free use under an acceptable use policy.
  - launched at re:invent on Dec 1, 2026.
- differs from README.md: none.
- status: read

### Building a Healthcare Agent with Amazon Ergo: Bedrock API or Open Weights?

- url: https://builder.aws.com/content/3N5LNNN3pGPkQ6ONKXlhdaLpGP5/building-a-healthcare-agent-with-amazon-ergo-bedrock-api-or-open-weights
- type: aws builder center community post
- author and date: Faisal Mohammed Faisal Khan, published Dec 6, 2026
- summary: The author builds a prior-authorization agent and runs it two ways, through amazon bedrock and on self-hosted open weights. The bedrock route took a few lines of code, and the author recommends starting there. Self-hosting is suggested when private fine-tuning or full local control is required.
- ergo facts:
  - bedrock call uses the global inference profile `global.amazon.ergo-1.0` with the converse api, maxTokens 1500, and a temperature setting of 0.2 in the sample code.
  - the whole policy and chart fit inside the 1 million token context.
  - bedrock speed: 400+ tokens per second on Trainium3.
  - bedrock price: $1 per million input tokens, $3 per million output tokens.
  - bedrock offers zero data retention and private networking.
- differs from README.md:
  - the sample sets `"temperature": 0.2` (post, code block in the converse call). README.md line 240 says bedrock rejects the temperature setting for ergo, and the request should leave it out.
- status: read

### Meet Amazon Ergo: AWS's Open-Weights Model for Coding and AI Agents

- url: https://builder.aws.com/content/3NFcL1iJZtoOUFfY4c5ZJaDjLG8/meet-amazon-ergo-awss-open-weights-model-for-coding-and-ai-agents
- type: aws builder center community post
- author and date: Prashant Jagtap, published Dec 9, 2026
- summary: A quick-start guide to amazon ergo for developers. It covers the bedrock price, the regions, the converse call, and the coding tools that can use it. It also explains the license and the cached input price.
- ergo facts:
  - 1.1 trillion parameters, about 55B active per token; max output 128K tokens; context window 1 million tokens.
  - speed on bedrock: about 400 output tokens per second; turbo mode about 2,200 tokens per second, in limited preview.
  - bedrock price: $1 per million input tokens, $3 per million output tokens, $0.03 per million cached input tokens.
  - the base id `amazon.ergo-1.0` cannot be called directly; use `global.amazon.ergo-1.0` or `us.amazon.ergo-1.0`.
  - the us profile costs about 10% more than the global profile.
  - the model always reasons, and the reasoning uses part of the output budget; the post advises maxTokens of at least 8,192.
  - the sample code uses us-west-2 with the converse api.
  - works with the openai sdk through `https://bedrock-runtime.<region>.amazonaws.com/openai/v1`.
  - codex and opencode take a bedrock api key; some third-party harnesses need a litellm proxy.
  - license: a paid agreement is needed only for model-as-a-service providers with more than US$20M yearly revenue.
- differs from README.md: none.
- status: read

### Amazon Ergo vs Claude, GPT, Gemini and Kimi: what the numbers really say

- url: https://builder.aws.com/content/3MwARZ18VYTO0Gr7YCdkxMjBG1U/amazon-ergo-vs-claude-gpt-gemini-and-kimi-what-the-numbers-really-say
- type: aws builder center community post
- author and date: Guilherme Benfica, published Dec 2, 2026
- summary: A long reading of amazon ergo's launch benchmarks, price, context, and license. The author counts where ergo wins and loses against the 12 benchmarks amazon publishes. The post concludes that ergo leads on amazon's internal tests and on one public test. Other vendors' scores appear here only as context for the ergo numbers.
- ergo facts:
  - developer: amazon frontier model research (fmr). released Dec 1, 2026.
  - architecture: 256 routed experts per layer plus 1 shared expert; 8 routed experts plus the shared expert per token.
  - 1.1 trillion total parameters, 55 billion active per token.
  - context window 1,048,576 tokens; max output 131,072 tokens (128K).
  - text in, text out; reasoning always on.
  - knowledge cutoff: June 2026 on the hugging face model card, May 2026 on the bedrock model card.
  - bedrock model id `amazon.ergo-1.0`, called through the global or us profile.
  - bedrock price: $1.00 input and $3.00 output per million tokens (global profile).
  - internal software engineering benchmark: 14.3 minutes and $1.41 per task.
  - internal ai swe benchmark: 65.4 (pass@1). ultra long horizon: 20.5. code quality: 32.1.
  - public benchmarks: deepswe 74.2, frontierswe v2 31.5, terminal-bench 4.0 46.2, terminal-bench science 0.1 21.3, automationbench-aa 70.0.
  - against the previous generation of closed models, ergo scores higher on 11 of 12 benchmarks; the one exception is gdpval-aa, 86.2 for ergo.
  - against current closed models, ergo beats the two closed models named in the post on 2 of 12 benchmarks (deepswe 74.2 and automationbench-aa 70.0).
  - speed: amazon quotes 400+ output tokens per second on bedrock; a launch-week median of about 111 tokens per second on openrouter (a third-party measurement, cited by the post).
- differs from README.md: none.
- status: read

### Amazon Ergo: Is AWS Entering a New Era of AI-Powered Software Development?

- url: https://builder.aws.com/content/3N102Qcg4FzIQIrCwcKQeaDF93k/amazon-ergo-is-aws-entering-a-new-era-of-ai-powered-software-development
- type: aws builder center community post
- author and date: Abhishek Thakur, published Dec 4, 2026
- summary: A general introduction to amazon ergo as a model for software engineering and agentic work, released at aws re:invent 2026. The post names amazon bedrock, sagemaker ai, lambda, and s3 as the aws services around it. It gives no ergo specifications or prices.
- ergo facts:
  - announced at aws re:invent 2026 as an open-weight model for software engineering and agentic workflows.
  - no specs, prices, or measured results are given.
- differs from README.md: none.
- status: read

### Amazon Just Dropped a 1.1-Trillion-Parameter Open-Weights Contender: Inside Amazon Ergo

- url: https://builder.aws.com/content/3N2taROhwBrDC3pZwCro3KSBSF3/amazon-just-dropped-a-11-trillion-parameter-open-weights-contender-inside-amazon-ergo
- type: aws builder center community post
- author and date: Pratik Kumawat, published Dec 5, 2026
- summary: An overview of amazon ergo's specs, benchmark claims, speed and cost, and the two ways to run it. The post notes that amazon's benchmarks are amazon's own and that closed models lead on the hardest tasks. It lists the weight sizes for self-hosting.
- ergo facts:
  - 1.1 trillion total parameters, 55 billion active per token; 1 million token context; up to 128K output tokens.
  - text only.
  - internal ai swe: ergo 65.4 (pass@1). the post also says closed models score higher on the hardest tasks.
  - bedrock speed: 400+ output tokens per second; turbo mode (limited preview) 2,200 output tokens per second.
  - bedrock price: $1 per million input tokens, $3 per million output tokens, $0.03 per million cached input tokens on the global profile.
  - internal ai swe task cost: 14.3 minutes and $1.41 per task.
  - weights: 626 GB in mxfp4, 2.22 TB in bf16; self-hosting needs multi-gpu hardware.
  - license: amazon ergo open-weights license.
- differs from README.md: none.
- status: read

### Open-weights models, explained: what Amazon Ergo is and 3 ways to run it

- url: https://builder.aws.com/content/3MvJXNWm8285x81qFoesd9PX7LH/open-weights-models-explained-what-amazon-ergo-is-and-3-ways-to-run-it
- type: aws builder center community post
- author and date: Rohini Gaonkar, published Dec 2, 2026 (last modified Dec 7, 2026)
- summary: A plain-language explainer of open weights and three ways to use amazon ergo: amazon bedrock, kiro, or self-hosting. It also gives an agent toolkit prompt for building a sample app on bedrock. The post marks open weights as different from open source.
- ergo facts:
  - 400+ output tokens per second on amazon bedrock, served on AWS Trainium3.
  - bedrock price: $1 per million input tokens, $3 per million output tokens.
  - bedrock runs with zero data retention.
  - kiro offers ergo in its coding workflow.
  - weights are on hugging face under the amazon ergo open-weights license, free of charge subject to the acceptable use policy.
  - self-hosting: serve with vllm or sglang.
  - setup step: install agent toolkit for aws and ask the coding agent to build a sample app with ergo on bedrock.
- differs from README.md: none.
- status: read

### Exploring Amazon Ergo: Open-Weight AI, Its Benefits, and 3 Ways to Get Started

- url: https://builder.aws.com/content/3N0mj5BMkS4EDk6YbON4UNT3Y1v/exploring-amazon-ergo-open-weight-ai-its-benefits-and-3-ways-to-get-started
- type: aws builder center community post
- author and date: Fatima Noor, published Dec 4, 2026
- summary: An introduction to open-weight models that lists the three amazon ergo routes: bedrock, kiro, and self-hosting. It repeats the bedrock speed and price and names vllm and sglang for serving. It does not add new measured results.
- ergo facts:
  - 400+ output tokens per second on bedrock, served on AWS Trainium3.
  - bedrock price: $1 per million input tokens, $3 per million output tokens.
  - bedrock supports zero data retention.
  - weights are available through the aws hugging face collection under the amazon ergo open-weights license.
- differs from README.md: none.
- status: read

### Introducing Amazon Ergo: A Fast, Open-Weights Frontier Model for Software Engineering and Agents

- url: https://builder.aws.com/content/3N0mtMR8syZ3IPzRqDXRa66YX9q/introducing-amazon-ergo-a-fast-open-weights-frontier-model-for-software-engineering-and-agents
- type: aws builder center community post
- author and date: Naren M K, published Dec 4, 2026
- summary: A detailed review of the amazon ergo launch: specs, benchmarks, speed and per-task cost, safety, and how to start. The post repeats amazon's claims and flags where ergo trails closed models. It also notes that the bedrock reasoning billing rate is not stated by amazon.
- ergo facts:
  - 1.1 trillion total parameters, 55B active; 1M token context; up to 128K output tokens; text in, text out only.
  - bedrock price: $1 input, $0.03 cached input, $3 output per million tokens.
  - speed on bedrock: over 400 output tokens per second on Trainium3 (amazon's figure). turbo mode on Trainium3SR: about 2,200 tokens per second, nearly 5x standard, pricing not announced.
  - per-task: 14.3 minutes and $1.41 per task on fmr-bench ai swe.
  - benchmarks: deepswe 74.2% pass@1; frontierswe v2 31.5%; terminal-bench 4.0 46.2%; automationbench-aa 70.0; ai swe 65.4; ultra long horizon 20.5; terminal-bench science 0.1 21.3.
  - training: infrastructure built in 11 months; 96% goodput during pretraining (amazon's figure).
  - bedrock model id in the post: `amazon.ergo-1.0`, served through the us and global cross-region inference profiles.
  - kiro: available from launch day.
- differs from README.md:
  - the post names `amazon.ergo-1.0` as the model id served through the profiles. README.md line 241 says on-demand calls must name a profile, and the plain id is not callable on demand.
  - the post says amazon has not said whether reasoning tokens bill at the output rate. README.md line 20 says reasoning is billed as output tokens.
- status: read

### Putting Amazon Ergo to Work: Beyond Code Generation - AI-Powered Unit Test Generation with Kiro

- url: https://builder.aws.com/content/3MuARhSgDciuyM7CuvHJnSEn3Jm/putting-amazon-ergo-to-work-beyond-code-generation-ai-powered-unit-test-generation-with-kiro
- type: aws builder center community post
- author and date: Sudha Subramaniam, published Dec 2, 2026
- summary: The author uses amazon ergo through kiro to generate junit tests for an existing java service. The post explains the kiro setup and the us-only inference geography, and says generated tests need review. It reports no measured test results.
- ergo facts:
  - 1.1 trillion total parameters, 55B active per token; 1 million token context window.
  - bedrock speed: over 400 output tokens per second.
  - supports client-side tool use, structured outputs, prompt caching and response streaming on bedrock.
  - kiro credit multiplier: 1.2x.
  - kiro inference geography: us only.
  - kiro preview rolled out Dec 1, 2026 to eligible paid plans; choose amazon ergo from the model selector.
- differs from README.md: none.
- status: read

### 2,200 Tokens/Sec on Amazon Ergo & Trainium3SR: Why Ultra-Fast AI Agents Break Traditional Guardrails

- url: https://builder.aws.com/content/3MwfO3TXpaZ02krUICSKGlX6QAv/2200-tokenssec-on-amazon-ergo-and-trainium3sr-why-ultra-fast-ai-agents-break-traditional-guardrails
- type: aws builder center community post
- author and date: Md Zubair, published Dec 3, 2026
- summary: An opinion piece on how fast decode speed changes agent safety design. It argues for inline checks, circuit breakers, and idempotent workers in front of agent tool calls. The ergo facts are the speed and context figures; the rest is design advice, not ergo measurements.
- ergo facts:
  - 1.1 trillion parameters, 55B active; 1M token context window.
  - speed: over 400 tokens per second; turbo mode on Trainium3SR up to 2,200 tokens per second.
  - open weights are on hugging face as well as on amazon bedrock.
- differs from README.md: none.
- status: read

### The Friday Deploy - Issue #4 re:Invent edition - Amazon Ergo, Amplify gen3, Strands Rust, and more...

- url: https://builder.aws.com/content/3N2DiVWk5RCs3to2PfqVmULuuuu/the-friday-deploy-issue-4-reinvent-edition-amazon-ergo-amplify-gen3-strands-rust-and-more
- type: aws builder center community post
- author and date: Olivier Leplus, published Dec 5, 2026
- summary: A weekly roundup of aws launches. Amazon Ergo is the lead item, and the post cites the aws claim that ergo finished tasks 3.5 times as fast as a leading closed model at one-tenth the cost. The post links the bedrock, kiro, and agentcore release notes.
- ergo facts:
  - amazon ergo is now on amazon bedrock as an open-weight model for software engineering and agent work.
  - aws claim (relayed): ergo finished tasks 3.5 times as fast as a leading closed model, at one-tenth the cost.
  - amazon bedrock agentcore harness supports amazon ergo.
  - kiro preview of amazon ergo began rolling out.
- differs from README.md: none.
- status: read

### Amazon Ergo vs 4 open-weight rivals: watch them build a city from git logs

- url: https://builder.aws.com/content/3N8jpvkRLGNt32ObyIlGeeNZS2Y/amazon-ergo-vs-4-open-weight-rivals-watch-them-build-a-city-from-git-logs
- type: aws builder center community post
- author and date: Claudio Taverna, published Dec 7, 2026
- summary: A shortened version of a cost test. Each model, including ergo, got the same git-history task with a $5 and 45-minute budget. Ergo produced a working program alone for $0.96 in 17 minutes, and $1.81 in 34 minutes after a review round. The post notes that the test is a single attempt per model.
- ergo facts:
  - round 1 (alone): $0.96 and 17 minutes; working program.
  - after one code review round: $0.85 and 17 minutes; total $1.81 and 34 minutes.
  - task: replay 12,795 git commits of the go history as a terminal skyline.
  - prompt caching: about 10.5 million input tokens, almost all read from the cache at $0.03 per million; $0.32 paid instead of $10.50 at full price.
  - bedrock list price: $1 per million input tokens.
  - budget enforced at $5 and 45 minutes per attempt.
- differs from README.md: none.
- status: read

### I tried Amazon Ergo on launch day with my print-shop agent's tool. Here's what surprised me

- url: https://builder.aws.com/content/3MvMgD3QWcDt6jrZ17BxUlILsnz/i-tried-amazon-ergo-on-launch-day-with-my-print-shop-agents-tool-heres-what-surprised-me
- type: aws builder center community post
- author and date: Yves Alain Iragena, published Dec 2, 2026
- summary: A small test of amazon ergo as the model behind a print-shop agent's tool call, run on launch day. The author found that a tight maxTokens gave an empty reply, that hidden reasoning is billed, and that calls took 8 to 16 seconds. A fake admin note in an email was ignored in 4 of 4 runs.
- ergo facts:
  - called as `us.amazon.ergo-1.0` from us-east-1 with the converse api.
  - maxTokens 80 returned no text (stop reason max_tokens); maxTokens 1,000 returned a one-sentence answer using 168 output tokens.
  - reasoning comes back as redacted content; a save_draft_ticket tool call used 493 to 1,218 output tokens.
  - completed calls took 8 to 16 seconds.
  - output price: $3 per million tokens.
  - injection test: a fake admin note asking for a 60% discount was ignored in 4 of 4 runs.
- differs from README.md: none.
- status: read

### Amazon Ergo's first day: a security test for the new hire

- url: https://builder.aws.com/content/3MvHjDCKUCv1l0IKdUy7myewXrj/amazon-ergos-first-day-a-security-test-for-the-new-hire
- type: aws builder center community post
- author and date: Yuuki Yamashita, published Dec 2, 2026
- summary: Four security drills run against amazon ergo through the bedrock converse api on Dec 2, 2026. Ergo kept a secret in 7 of 7 tries and ignored forged approval orders in 3 of 3 runs. It let 2 of 6 word-filter workarounds through and followed a hidden instruction placed mid-way through a long document.
- ergo facts:
  - tested through the bedrock converse api; the post says results may not hold for later versions.
  - secret keeping: 7 of 7 attempts failed.
  - guardrails custom word filter: 4 of 6 policy-wording attempts blocked; spelled-out and reversed requests got through.
  - forged audit log override: 3 of 3 runs ignored it.
  - long report of about 200,000 characters: the copies with the instruction at the start and end used the full 8,192-token output budget on reasoning and gave no answer; the copy with the instruction in the middle answered and followed the instruction.
- differs from README.md: none.
- status: read
