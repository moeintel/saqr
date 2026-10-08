# Production LLM Serving with vLLM

Source: [original faculty document](AI_in_Production_vLLM_Assignment_Kaggle_mk.docx), supplied by the student; extracted on 20 September 2026. Text order is preserved; Word table layout is flattened below.

Deadline from the separately supplied LMS calendar: 21 September 2026, 00:00, display timezone unspecified. The document contains no deadline.

Source ambiguity: the cover and rubric state 100 marks (+5 optional bonus), while Part 9 additionally states 5 marks for the semester-project summary. Preserve that task; its relationship to the total is unconfirmed.

## Extracted document text

AI in Production

Assignment: Production LLM Serving with vLLM



Platform

Kaggle Notebook

Recommended GPU

NVIDIA T4 (single T4 sufficient)

Recommended Model

Qwen/Qwen2.5-1.5B-Instruct

Assignment Type

Individual

Estimated Effort

5–7 hours

Total Marks

100 (+5 bonus)



Purpose:  This assignment focuses on production inference rather than model training. You will use vLLM on Kaggle GPUs to understand how workload characteristics affect latency, throughput, batching, and KV-cache pressure.



1. Learning Objectives

Deploy a small open-source instruction model using vLLM on Kaggle.

Use an OpenAI-compatible inference API instead of calling model.generate() directly.

Measure time to first token (TTFT), end-to-end latency, throughput, and tail latency.

Explain how prompt length affects prefill and how output length affects decode.

Investigate concurrency, continuous batching, KV-cache pressure, and saturation.

Make an evidence-based production deployment recommendation from measured results.

2. Scenario

You are an AI infrastructure engineer asked to deploy a language model as a production service. Getting the model to generate text is only the first step. Your team needs to know how the service behaves as prompts grow, outputs become longer, and more users arrive at the same time.

Engineering question:  How should we configure and operate this vLLM service so that it provides useful throughput without violating latency expectations on limited GPU resources?



3. Kaggle Environment and Constraints

This assignment is intentionally designed to be completed on Kaggle GPUs. A single NVIDIA T4 is sufficient. If Kaggle exposes two T4 GPUs, you may use the second GPU only for the optional bonus exercise.

Use a small model. Qwen/Qwen2.5-1.5B-Instruct is recommended.

Keep required prompt-length experiments at or below approximately 2,048 tokens.

Use concurrency levels 1, 2, 4, and 8. Concurrency 16 is optional if your session remains stable.

Do not make tensor parallelism or multi-GPU serving part of the required work.

If you encounter out-of-memory errors, reduce max-model-len, max-num-batched-tokens, or concurrency and document the change.

Suggested vLLM configuration

vllm serve Qwen/Qwen2.5-1.5B-Instruct \    --dtype float16 \    --max-model-len 8192 \    --max-num-batched-tokens 8192

If this configuration causes memory pressure in your Kaggle session, reduce --max-model-len to 4096. You should explain any configuration changes in your submission.

4. Part 1 — Inspect the Kaggle GPU (5 marks)

Run the following command in your notebook and record the environment you received:

!nvidia-smi

GPU model

available GPU memory

CUDA version

number of GPUs visible to the notebook

Question

Why is GPU memory important for LLM serving? Briefly discuss model weights, activations, KV cache, and concurrent requests.

5. Part 2 — Start and Verify a vLLM Server (10 marks)

Start vLLM programmatically from the Kaggle notebook. You may use Python subprocess so that the server runs while later cells execute. Expose the OpenAI-compatible API and wait until the server is ready before sending requests.

Example endpoint:  http://localhost:8000/v1/chat/completions

Deliverables

The server command or Python code used to launch vLLM.

Evidence that the server started successfully.

One successful inference request.

The generated response.

Question

Why would a production system expose an inference server instead of calling model.generate() directly inside application code? Give at least two production-related reasons.

6. Part 3 — Build a Benchmarking Client (15 marks)

Create a Python benchmarking function that sends requests to the vLLM server and records structured measurements. Use streaming responses when measuring TTFT.

prompt or request ID

approximate input-token count

actual output-token count where available

time to first token (TTFT)

end-to-end request latency

output generation time

output tokens per second

Store the measurements in a Pandas DataFrame and export them to CSV.

Input Tokens

Output Tokens

TTFT (s)

E2E Latency (s)

Output tok/s

128

64

…

…

…

Required mini-exercise

Run the same request five times. Compute mean, median, minimum, and maximum latency. Then explain why a single measurement is normally insufficient for benchmarking.

Important:  TTFT must come from the arrival of the first streamed token/chunk. Do not estimate TTFT by dividing total latency by output-token count.



7. Part 4 — Experiment 1: Prompt Length and Prefill (15 marks)

Keep output length approximately constant at 64 tokens and test prompts of approximately 128, 512, 1,024, and 2,048 tokens. Run each case at least three times and report the median.

Prompt Length

Median TTFT

Median E2E Latency

~128





~512





~1,024





~2,048





Required plot: Prompt Length vs TTFT.

Questions

What happens to TTFT as prompt length increases?

Which inference phase is primarily affected: prefill or decode? Explain.

Why can a request with 2,000 input tokens and only 20 output tokens still require substantial GPU computation?

Give at least two real production workloads that commonly create long prompts.

8. Part 5 — Experiment 2: Output Length and Decode (10 marks)

Keep the prompt approximately constant at 256–512 tokens. Request maximum outputs of 16, 64, 128, and 256 tokens. Measure TTFT, total latency, and output tokens per second.

Required plot: Output Length vs End-to-End Latency.

Questions

Does increasing output length strongly affect TTFT? Why or why not?

Why does total latency increase with longer outputs?

Which phase dominates this experiment? Explain why decode behaves differently from prefill.

9. Part 6 — Experiment 3: Concurrency and Continuous Batching (20 marks)

Simulate multiple users using ThreadPoolExecutor or another concurrency mechanism. Use an approximately 256–512 token prompt and 64 output tokens. Test concurrency levels 1, 2, 4, and 8. Concurrency 16 is optional.

requests per second

aggregate output tokens per second

median TTFT

median end-to-end latency

p95 end-to-end latency

Concurrency

Req/s

Output tok/s

Median TTFT

Median Latency

p95 Latency

1











2











4











8











Required plots: (1) Concurrency vs Throughput and (2) Concurrency vs p95 Latency.

Analysis questions

Why can throughput improve as concurrency increases?

What is continuous batching?

Why is continuous batching useful for requests with different output lengths?

At what concurrency did latency begin to rise significantly? Treat this as your approximate saturation point.

Interpretation target:  Look for the production trade-off: increasing concurrency can improve GPU utilization and throughput, but eventually queueing and contention increase latency.



10. Part 7 — KV Cache and PagedAttention (10 marks)

Use nvidia-smi before and during selected experiments to observe approximate GPU-memory usage. Compare a light workload with a heavier workload.

Case

Prompt Length

Concurrency

Approx. GPU Memory

A

256

1



B

2,048

8



Required explanation

Explain the relationship: Prompt → Prefill → KV Cache → Decode. Describe why more active sequences and larger contexts increase KV-cache pressure.

PagedAttention response

In approximately 150–250 words, explain why vLLM uses PagedAttention. Your answer should discuss KV-cache memory, memory fragmentation, dynamically growing sequences, concurrent users, and efficient allocation. A full mathematical derivation is not required.

11. Part 8 — Production SLO Challenge (10 marks)

Assume the service has the following objective: p95 end-to-end latency must remain below 6 seconds. Using your concurrency measurements, choose the highest concurrency level that satisfies the SLO. If none satisfy it, say so and explain what you would change.

Decision rule:  Your recommendation must be supported by your measurements, not by a generic claim about what vLLM should do.



Final production recommendation

Write approximately 300–500 words answering the following questions:

What configuration did you test?

Which workload produced the highest TTFT?

Which workload produced the highest throughput?

Where did the server begin to saturate?

What role did the KV cache play?

What concurrency level would you recommend for this setup?

If traffic increased by 10×, what architectural or configuration changes would you consider?

12. Submission Requirements

Submit the following files through the course website:

studentID_vllm_assignment.ipynb — complete, executable Kaggle/Jupyter notebook

results.csv — raw or consolidated measurements from the experiments

The notebook must contain setup, vLLM server startup, API verification, benchmark code, all three required experiments, KV-cache observations, plots, answers to all questions, and the final production recommendation.

Reproducibility:  Screenshots alone are not sufficient. Your measured results must be available in code outputs and/or CSV form, and the notebook should make it clear how each result was obtained.



13. Part 9 — Summary of Your Semester Project

5 Marks

Provide a short 200–300 word summary describing your semester project.

14. Use of AI Coding Assistants

You may use Cursor, ChatGPT, Claude, GitHub Copilot, Gemini, or similar tools. However, you remain responsible for the submitted code and analysis. You should be able to explain how TTFT is measured, how concurrency is generated, how percentiles are computed, and why your plots have the shapes you observe.

Include a short AI Usage Statement at the end of the notebook describing which tools you used and what they helped you with.

15. Evaluation Criteria

Assessment Area

Marks

What Strong Work Looks Like

Kaggle GPU setup and vLLM deployment

10

Correct, reproducible setup; environment and server configuration are clearly documented.

Benchmarking implementation

15

Automated and structured measurements; correct streaming TTFT; repeated trials; sensible statistics.

Prompt-length experiment

15

Controlled experiment, clear plot, and correct connection between prompt length, prefill, and TTFT.

Output-length experiment

10

Correct measurements and technically sound explanation of decode-related latency.

Concurrency and continuous batching

20

Genuine concurrent workload, throughput and tail-latency analysis, and a well-supported saturation point.

KV cache and PagedAttention

10

Correct conceptual explanation tied to memory observations and serving behavior.

Production SLO decision

10

Evidence-based SLO decision using measured p95 latency and throughput.

Engineering quality and presentation

10

Readable code, meaningful plots, well-organized notebook, clear explanations, and reproducibility.

16. Grading Standard

85–100% — Excellent — Measurements are reproducible, variables are controlled, interpretations are technically strong, and production conclusions are directly supported by evidence.

70–84% — Very Good — Implementation and analysis are substantially correct, with good production reasoning and only minor methodological or interpretive gaps.

60–69% — Satisfactory — Most tasks are completed, but analysis is more descriptive than explanatory and some links to serving architecture are incomplete.

50–59% — Basic — vLLM and some experiments work, but benchmarking or analysis is incomplete and production reasoning is limited.

Below 50% — Below Expectations — Major components are missing, results are not reproducible, measurements are incorrect, or explanations show limited understanding of the serving system.

16. Optional Bonus — Up to +5 Marks

Choose one optional investigation. The bonus is awarded for a hypothesis, a controlled experiment, measurements, and a technically sound explanation — not simply for enabling a feature.

A. Prefix caching: Use repeated requests with the same substantial prefix and investigate whether caching changes latency or compute behavior.

B. Mixed workloads: Run short interactive requests together with heavier long-prompt/long-output requests and investigate interference.

C. Dual-T4 experiment: If your Kaggle session exposes two T4 GPUs, run two independent vLLM servers (one per GPU), split requests between them, and compare aggregate throughput with a single server.


