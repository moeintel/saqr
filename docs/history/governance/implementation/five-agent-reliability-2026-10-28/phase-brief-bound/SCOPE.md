# Brief preparation output bound · 28 October 2026

## Authorization and bounded before/after

The user explicitly requested autonomous repair of Brief output exhaustion, citation failures and browser input, followed by one fresh all-five-agent local walkthrough with every live action disabled. Root delegated only the preparation-bound correction to this phase. This continues that approval; it does not enable model execution or native changes by this agent.

Before: new goal-first preparation uses `goal-first-brief-v4`, 4,096 output tokens, low reasoning and a 120-second total deadline. An actual previous preparation used all 4,096 output tokens as reasoning and produced no accepted brief.

After: new goal-first preparation uses `goal-first-brief-v5`. IFM K2 Horizon advertises one provider-local `brief_preparation_output_tokens` capability of 32,768, exposed through the existing Accounted Model Service. Other providers and replay retain 4,096. The workflow does not inspect provider/model identities. Low reasoning, the 120-second deadline, strict original schema, complete record/end-marker validation, native provenance, current permissions, full admission/reservation and deliberate retry controls are unchanged. The exact v4 record wire remains supported for history; advisory remains 4,096.

Concrete source diff:

```diff
+ OpenAICompatibleProvider.brief_preparation_output_tokens = 32768 for IFM K2 Horizon, else 4096
+ AccountedModelService.brief_preparation_output_tokens exposes the live capability, else 4096
- preparation prompt_version='goal-first-brief-v4', max_output_tokens=4096
+ preparation prompt_version='goal-first-brief-v5', max_output_tokens=self.model.brief_preparation_output_tokens
+ exact v5 preparation joins existing IFM local-schema/record allowlists; v4 remains
```

## Affected representations

Required code: `backend/src/saqr/workflows/goal_first.py`, `backend/src/saqr/model_service/service.py`, `backend/src/saqr/model_service/providers/openai_compatible.py`.

Focused regression sources: `tests/unit/test_goal_first_ifm_transport.py`, `tests/unit/test_brief_records.py`, and new `tests/unit/test_brief_preparation_bound.py` (absent before this phase).

Root separately owns synchronization of current architecture, runbook and implementation status; browser/native activation and final evidence. This agent records code and offline checks only.

## Exclusions and evidence limits

No automatic retry, hidden fallback, new model/router, arbitrary provider flags, partial-output salvage, allowance reset, old receipt edit, or Research/advisory/generic/replay bound increase. No native writes, model calls, restart, live collection, supplier messaging, purchases, private sharing, deployment, proposal/assessment/lock changes or export generation.

The larger finite cap is an engineering correction, not proof that a future request finishes within its original deadline. Current native case permissions, balance and capacity must admit the complete new bound. All earlier failures, usage, limits and history remain exact.

Primary contract references inspected read-only: [IFM reasoning](https://docs.ifm.ai/docs/reasoning.md), [IFM chat completions](https://docs.ifm.ai/docs/chat-completions.md), [official K2 Horizon model card](https://huggingface.co/IFM/K2-Horizon-375B-A23B/raw/main/README.md). The reasoning documentation declares low/medium/high, with no documented thinking-off switch or separate numeric reasoning allowance. The model card gives a finite 32,768-token request example. This phase retains the existing low mode and existing sampling behavior.

## Coordinated shared-test synchronization

Root separately assigned the citation successor to another agent (`agent-conversation-v4`). This phase owns the shared transport test file and updates only its Qualification prompt-version assertion to v4 at root’s explicit request. Brief advisory remains v3. The citation source and schema changes belong to the separate citation phase.
