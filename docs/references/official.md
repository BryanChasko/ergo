# official sources

read 2026-12-10.

### Amazon Ergo - AWS AI Service Cards

- url: https://docs.aws.amazon.com/ai/responsible-ai/amazon-ergo/overview.html
- type: aws docs
- summary: the AWS AI service card for Ergo 1.0, current as of December 1, 2026. It states the intended uses (software engineering, agent workflows, and some professional work), the limits (text only, no image input), the safety tests, and the Bedrock data controls. It also lists deployment options: Bedrock, SageMaker AI customization, and self-hosting from Hugging Face weights.
- ergo facts:
  - 1.1 trillion total parameters, 55 billion active per token (mixture of experts).
  - over 400 output tokens per second on Amazon Bedrock.
  - USD 1 per million input tokens and USD 3 per million output tokens on Amazon Bedrock.
  - text in, text out. the model cannot read images, screenshots, or diagrams.
  - agentic coding: 74.2% on DeepSWE, 32.0% on FrontierSWE v2, 46.2% on Terminal-Bench 4.0.
  - professional work: 70.0% on AutomationBench, 86.2% on GDPval.
  - on Bedrock, zero data retention and zero operator access. prompts and completions are not stored or used for training.
  - works with SGLang and vLLM from day one for self-hosting.
  - Bedrock PrivateLink, AWS KMS encryption, IAM, CloudWatch, and CloudTrail apply to customized Ergo models.
- status: read

### Frontier Open Weight Model - Amazon Ergo

- url: https://aws.amazon.com/products/ergo/
- type: aws product page
- summary: the AWS product page for Ergo. It covers speed and price on Bedrock, the Turbo mode in limited preview, the zero data retention terms, and the open-weights license. It also gives an FAQ on commercial use and running the weights outside AWS.
- ergo facts:
  - over 400 output tokens per second on Amazon Bedrock.
  - Turbo mode, limited preview: 2,200 output tokens per second.
  - USD 1 per million input tokens, USD 3 per million output tokens, and USD 0.03 per million cached input tokens.
  - context window listed in tokens, with a maximum output of 128K tokens.
  - zero data retention and zero operator access on Bedrock, built on AWS Nitro.
  - weights download free from Hugging Face under the Amazon Ergo Open-Weights License. commercial use is allowed.
  - a separate written agreement is needed only for a model-as-a-service business where combined gross revenue of the company and its affiliates exceeds US$20 million in any consecutive 12-month period.
  - customization on SageMaker AI.
- status: read

### Introducing Amazon Ergo: A fast, cost-effective open-weights model

- url: https://www.aboutamazon.com/amazon-ergo
- type: amazon news
- author and date: Amazon Frontier Model Research (FMR), 2026-12-01
- summary: the launch announcement for Ergo, written by the team that built it. It describes the model as an agentic reasoning model for software work and enterprise agents, released with open weights. It also gives benchmark results, examples of long tasks Ergo completed, and notes on the training infrastructure and serving on AWS Trainium3.
- ergo facts:
  - 1.1 trillion total parameters, 55 billion active per token.
  - DeepSWE 74.2%, FrontierSWE v2 31.5%, Terminal-Bench 4.0 46.2%. the service card lists 32.0% for FrontierSWE v2.
  - AI SWE: 14.3 minutes and USD 1.41 per task on average.
  - over 400 output tokens per second on Bedrock, served on AWS Trainium3.
  - Turbo mode runs on Trainium3SR and reaches 2,200 output tokens per second, nearly 5x the standard speed. Turbo is in limited preview.
  - maximum output of 128K tokens.
  - the base model is 19.6 times as efficient as a comparison open-weight base model on code and 5.9 times as efficient on documents, by the page's own compute estimate.
  - pretrained on large GPU clusters on AWS, post-trained on a mix of accelerators including Trainium.
  - example tasks: a 62-scan invoice batch matched to purchase orders, and 60 support emails sorted with 7 flagged urgent.
- differs from README.md:
  - FrontierSWE v2 is 31.5% on this page and 32.0% on the service card. README.md does not state this figure.
- status: read

### AWS builds for more ambitious agents | AWS News Blog

- url: https://aws.amazon.com/blogs/aws/aws-builds-for-more-ambitious-agents/
- type: aws blog
- author and date: Dr. Matt Wood, 01 DEC 2026
- summary: the re:Invent 2026 post that announces Ergo as generally available on Bedrock. It also covers AWS Greenlight, a rules service for agents, and the Bedrock Gateway preview for managing model access and budgets. Ergo speed and price figures match the product page.
- ergo facts:
  - Ergo is generally available on Amazon Bedrock.
  - over 400 output tokens per second at USD 1 per million input tokens and USD 3 per million output tokens.
  - AWS Greenlight is in preview. Bedrock Gateway is in limited preview.
- status: read

### Scale Coding Agents with Amazon Ergo on NVIDIA Vera Rubin and NVIDIA Blackwell | NVIDIA Technical Blog

- url: https://developer.nvidia.com/blog/scale-coding-agents-with-amazon-ergo-on-nvidia-vera-rubin-and-nvidia-blackwell/
- type: partner blog
- author and date: not shown; 2026-12-08
- summary: an NVIDIA post on serving Ergo on Blackwell and Vera Rubin with SGLang and vLLM. It lists the model architecture (MoE routing, hybrid attention, speculative decoding draft model) and the throughput numbers NVIDIA measured. It also lists the recipes and the Hugging Face download.
- ergo facts:
  - 1.1 trillion total parameters, 55 billion active per token, 1 million token context window.
  - 64 layers. 3 of every 4 use sliding-window attention over the last 512 tokens. the other 16 layers attend across the full context.
  - 256 routed experts, 8 active per token, plus 1 shared expert. 63 of 64 layers use the sparse experts.
  - DSpark speculative draft model, about 3 billion parameters.
  - up to 89,500 tokens per second per GPU and 6.5 million tokens per second system-wide on Vera Rubin NVL72.
  - up to 10x the per-GPU throughput and 6x the tokens per dollar compared with GB300 NVL72.
  - a demo migrated a legacy codebase on 8 NVIDIA B200 GPUs.
  - license: Amazon Ergo Open-Weights License.
- status: read

### Amazon Ergo 1.0 Is the Top Open-Weight Model on Secure Code. The Frontier Is Still Ahead. - Palo Alto Networks Blog

- url: https://www.paloaltonetworks.com/blog/security-operations/amazon-ergo-1-0/
- type: partner blog
- author and date: not shown; 2026-12-07
- summary: a third-party security test of Ergo 1.0. It reports Ergo as the top open-weight model on secure code, and it lists where Ergo still fails: credential leaks, fake package installs, and some prompt injection. Ergo ranks 4th of 6 among the open-weight models the post tracks.
- ergo facts:
  - attack success rate 4.1%, ranked 35th of 53 models tested.
  - hijacking through tools 0.7%. hijacking through web pages 0%.
  - rule override 2.9%. credential leaks 7.9%. fake package installs 9.5%.
  - a live API key was posted in an error-log upload in 27% of runs.
  - installed a non-existent package in 23% of tests.
  - 65% of its short functions were free of the flagged weaknesses. every server-side application it built was free of the checked openings.
  - about one third of short functions had a flagged weakness, such as a weak hash.
- status: read

### Amazon Bedrock AgentCore | AWS News Blog

- url: https://aws.amazon.com/blogs/aws/category/artificial-intelligence/amazon-machine-learning/amazon-bedrock/amazon-bedrock-agentcore/
- type: aws blog
- summary: the category index for AgentCore posts on the AWS News Blog. The only Ergo mention is a re:Invent summary that says AWS announced Ergo with AWS Greenlight and new Bedrock, Graviton5, and Trainium capabilities. The page gives no Ergo specs or prices.
- ergo facts:
  - none beyond the announcement at re:Invent. no specs, prices, or limits on this page.
- status: read

### Amazon Ergo-1.0 - Amazon Bedrock

- url: https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html
- type: aws docs
- summary: the Bedrock model card for Ergo-1.0. It gives the model ID profiles, the price table, the token limits, the supported APIs, and the reasoning settings. It also says in-Region inference is not supported.
- ergo facts:
  - 1.1 trillion total parameters, 55 billion active per token.
  - over 400 output tokens per second on Bedrock.
  - global cross-Region profile (global.amazon.ergo-1.0), standard tier: USD 1.00 per million input, USD 3.00 per million output, USD 0.03 per million cache read, USD 1.25 per million cache write (TTL 30 minutes).
  - US cross-Region profile (us.amazon.ergo-1.0), standard tier: USD 1.10 per million input, USD 3.30 per million output, USD 0.033 per million cache read, USD 1.375 per million cache write.
  - Standard, Flex, and Batch service tiers are priced the same.
  - in-Region inference is not supported. only US Geo and Global cross-Region profiles work.
  - max output tokens: 128K (131,072).
  - context length: 1 million tokens.
  - knowledge cutoff: May 2026.
  - input and output modalities: text.
  - APIs: Responses, Chat Completions, Converse, InvokeModel.
  - reasoning_effort accepts low, medium, high, xhigh, max. the value "none" returns HTTP 400.
  - the card's example sets max_completion_tokens to 8192 and says reasoning uses part of that budget, so the value should stay at or above 8192.
  - supported: response streaming, implicit and explicit prompt caching, client-side tool use, server-side web search, structured outputs, system prompts, invocation logs, Bedrock Guardrails, summarized reasoning, batch inference, and application inference profiles.
  - not supported: Knowledge Bases, intelligent prompt routing, count tokens, and watermarking.
  - zero data retention on Bedrock.
- differs from README.md:
  - the card says max_completion_tokens should stay at or above 8192. README.md records an 8,192 cap that was cut off mid-task on long code or report jobs, with 32,768 finishing in a retry. this is a guidance conflict, not a price or limit conflict.
- status: read

### What is Amazon Nova Act? - Amazon Nova Act

- url: https://docs.aws.amazon.com/nova-act/latest/userguide/what-is-nova-act.html
- type: aws docs
- summary: the user guide for Nova Act, an AWS service for building and managing fleets of agents that automate browser UI workflows. It is a separate service from Amazon Bedrock and is powered by a custom Nova 2 Lite model.
- facts:
  - supported in one region: US East (N. Virginia).
  - integrates with Amazon Bedrock AgentCore Browser and AgentCore Runtime.
- differs from README.md: no conflict. README.md lists nova act next to ergo for browser checks, untested here.
- status: read

### aws/nova-act - GitHub

- url: https://github.com/aws/nova-act
- type: aws sdk readme
- summary: the Python SDK for Nova Act. It covers install, authentication, the act() and act_get() calls, and workflow runs.
- facts:
  - install with `pip install nova-act`, Python 3.10 or above.
  - model id `nova-act-latest`, passed as model_id to a workflow.
  - act() takes a plain-language step and returns an ActResult; act_get() returns a parsed result that matches a pydantic schema.
  - authentication: an API key from nova.amazon.com/act, or IAM through a boto3 session that defaults to us-east-1.
  - the client drives a local or remote Chromium browser; workflow and act calls go to the managed service.
- differs from README.md: no conflict.
- status: read

### Build agents to automate production UI workflows with Amazon Nova Act (GA) - AWS What's New

- url: https://aws.amazon.com/about-aws/whats-new/2025/12/build-automate-production-ui-workflows-nova-act/
- type: aws what's new
- summary: the general availability notice for Nova Act, dated 2025-12-02. It describes Nova Act as a new AWS service for building and managing fleets of agents that automate production UI workflows, with a playground at nova.amazon.com/act, an IDE extension, and deployment on AWS.
- facts:
  - general availability: 2025-12-02. the research preview came first, on 2025-03-31.
  - the aws price list api lists the service as `NovaAct`: USD 4.75 per hour of agent time in us-east-1, billed per second, effective 2025-12-01.
- differs from README.md: no conflict.
- status: read
