# Ordinary advice after terminal preparation

The missing reply action after fallback was reproduced before editing. The renderer now exposes the existing task-specific reply or approval for a saved message after terminal succeeded/fallback/stale/failed preparation. Shared context checks suppress reply paths during pending/running/recovery, unsettled inputs, paused/stopped or read-only operation. Initial creation/preparation remains separate.

The same check is applied to direct saved-message reply, new follow-up auto-advice and the fresh case after reviewed approval. Existing native agent_conversation permissions, exact source/provider/task snapshot, allowance/capacity/accounting guards and complete citation validation remain unchanged. No backend change was required. The saved-message action reuses its native ID/body and context-reply key; it creates no duplicate statement, intake call or retry.

115 focused tests pass, including actual-controller saved-message continuation, one-save follow-up behavior, permission-only review, fresh pending-state refusal, first-entry preparation, exact citation/usage/draft/source custody. The failed regression log and exact before bytes remain preserved. Root owns combined web/docs checks and actual sole remaining native reply trial; this source phase establishes no provider/latency/format success.
