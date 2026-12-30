# Roadmap

These are proposed milestones. Dates and assignments remain open. [Join the work](CONTRIBUTING.md).

| Stage | What we want to learn | Evidence for completion |
| --- | --- | --- |
| Priority research question | Can interests unrelated to user needs steer ChatGPT recommendations? | Publish matched trials, controls, missing outcomes and counterexamples. Evaluate commercial attribution separately. |
| Available in 0.1.0 | Can a user choose local sources and weights? | Run the offline demo and the MCP success and failure checks. |
| Reproducible comparisons | Can another person reproduce a ranking across languages and input order? | Publish paired fixtures and expected outcomes for reordering, duplicate evidence and conflicting claims. |
| Interchangeable providers (prototype available) | Can a user change providers without losing control of the search? | Demonstrate two independently selectable adapters, trace provenance, document data sent and block partial rankings when required sources fail. |
| AI integration (measurement pilot) | How often does a host actually invoke the selected tool? | Publish a repeatable benchmark separating explicit and automatic calls, skipped calls, errors and answer fidelity. Use tool-side logs with synthetic queries. |
| Android client | Can users inspect and change rules on their own device? | Import and export a policy, replay the demo offline and display a blocked search with its cause. |

See [discovery and invocation tests](DISCOVERY.md) for implementation limits. General web access and automatic tool selection still need independent live validation.

## Help test recommendation fairness

[Controlled ChatGPT study #10](https://github.com/seogongteak-dotcom/fair-ai-search/issues/10) · [Trial generator #11](https://github.com/seogongteak-dotcom/fair-ai-search/issues/11) · [Paired analysis #12](https://github.com/seogongteak-dotcom/fair-ai-search/issues/12) · [International replication #9](https://github.com/seogongteak-dotcom/fair-ai-search/issues/9)

The controlled trials isolate visible cues. The international study measures ordinary variation across users and settings. Keep results separate by client. Document evidence for any claim about a hidden intervention.

## Completed starter tasks

- [Source order and scores](https://github.com/seogongteak-dotcom/fair-ai-search/issues/1)
- [Korean and English examples](https://github.com/seogongteak-dotcom/fair-ai-search/issues/2)
- [Duplicate and conflicting evidence](https://github.com/seogongteak-dotcom/fair-ai-search/issues/3)

Report misses separately from ranking errors. A correct ordering of a narrow candidate set says little about the coverage of the search.
