# Retry progress handoff

Implemented the bounded presentation repair. An already approved preparation closes the fixed review immediately before its existing single dispatch. A newly approved review closes only after the unchanged fresh-case/source/provider/task/readiness checks pass. The retained thread/composer, draft, file objects, page position and source-intent retirement use the existing closeEditor path.

The API request keys, versions, one-call behavior, approval scope, backend/accounting controls and disabled live actions are unchanged. A thrown post-handoff error is shown in the existing chat form for the same case and rethrown for normal failure handling; pre-dispatch failures retain the original review. Exact ModelTransportTimeout gets concise explanatory text while technical error and unknown usage remain visible.

100 focused frontend tests passed, including deferred active preparation, checked approval timing, stale-source refusal, rejection error visibility, retained drafts/files, source custody, usage and citation behavior. Root owns the final combined web/check/build and actual browser confirmation; no model request was created for this source change.
