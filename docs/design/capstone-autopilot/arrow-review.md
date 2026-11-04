# Capstone arrow and readability review · 4 November 2026

The diagram remains one A4 overview of the supplied design, with eight stages and 27 components. The original architecture data is unchanged. This review corrects graphical ambiguity and improves readability; it does not change Saqr, study protocols or operating permissions.

| Connection | Meaning retained in the revised diagram |
|---|---|
| Requirements → orchestrator → three agents | Requirements feed planning; the orchestrator delegates. Specialist use of shared services is grouped without claiming simultaneous execution. |
| Profiler → predictive intelligence; predictions + inventory → optimizers | Forecasts and actual hardware constraints support configuration and allocation proposals. |
| Candidates → benchmark/simulate → rank → governance | Unsafe candidates are rejected; recommendations still pass the proposed policy/change controls. |
| Approval → deployment → serving engine | This is an **approved-only configuration path**, shown dashed burgundy. Pending/rejected approval terminates at a hold. It is separate from live client requests. |
| Gateway → Switchyard → Dynamo → engine | Conceptual model selection precedes worker selection and generation. These boxes specify roles, not proof of a deployed service chain. |
| Engine → OR → aggregated/disaggregated → GPUs | One serving layout is selected; the alternatives merge into the GPU execution layer. |
| Serving engine → gateway | The navy return represents generated-token delivery, not a direct response from a GPU inventory record. It abstracts intermediate transport hops. |
| Runtime/GPU telemetry → history → training/validation → evaluation | Observations and controlled evaluation support the next decision cycle. |
| Evaluation → profiler / orchestrator | Green feedback is shown separately from current client traffic; it does not grant autonomous deployment authority. |

The source tags key edges with source/target IDs and approval/layout conditions. Tests retain these semantics alongside exact node identities. Browser checks inspect every node's text bounds, whole-page text bounds and orthogonal arrow segments against text rectangles. The diagram uses stage numbers, explicit arrow labels and a compact reading key, so meaning does not depend on colour alone.

Primary-source cross-checks, read on 4 November 2026:

- [NVIDIA NeMo Switchyard](https://github.com/NVIDIA-NeMo/Switchyard) describes model selection across a configured model/provider pool, with gateway/harness integration owned by the application. Its current standalone server is described for demos/local evaluation; the diagram does not approve that as a production deployment.
- [NVIDIA Dynamo overview](https://www.nvidia.com/en-us/ai/dynamo/) describes worker routing and supported serving backends including vLLM and TensorRT-LLM.
- [Dynamo disaggregated serving](https://docs.nvidia.com/dynamo/latest/knowledge-base/concepts/system-architecture/disaggregated-serving) distinguishes worker selection, prefill/decode execution and KV transfer. The diagram retains aggregated/disaggregated alternatives; actual version, backend, topology, integration and measured benefit remain unverified.

No PDF is generated during this design revision. The diagram remains editable HTML/SVG, with the previous editions preserved.
