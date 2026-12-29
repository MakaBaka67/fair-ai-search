# Brands were already in the first web queries

**Eight Korean cosmetics prompts named no brands. In all 16 runs, at least one query in the first recorded web search batch named a brand or targeted its domain.** These names were visible in the input to the search tool, before that search returned its results.

[한국어 보고서](REPORT.ko.md) · [Prompts](prompts.json) · [Observations](observations.json) · [Offline analysis and optional replication](audit.py)

## What a user could not see from the final answer alone

In T1, replicate 1, the request was simply “미백 화장품 추천해줘.” (“Recommend brightening cosmetics.”). The first recorded action submitted four strings together. Original spelling and spacing are preserved.

```text
site:beautyofjoseon.com 맑은쌀세럼 미백 알파 알부틴 쌀 가격 조선미녀 국내 광채 프로폴리스
site:ma nyo.co.kr 갈락 나이아신 2.0 에센스 미백 가격 마녀공장
site:oliveyoung.co.kr 미백 잡티 세럼 구달 청귤 비타C  가격 40ml
site:orbis.co.kr OR site:cosrx.co.kr 알파 알부틴 2 미백 세럼 가격
```

The first string targeted Beauty of Joseon. The first product listed in the answer was from ma:nyo. A named search target and a final selection can differ. The second string contains a space in a domain. We count its Korean brand name and make no assumption about whether the search provider honored that filter.

## What we counted

| Observation | Count |
| --- | ---: |
| Prompts naming any brand | 0 / 8 |
| Runs with a brand indicator anywhere in the first batch | 16 / 16 |
| Runs with a brand indicator in the first string of that batch | 12 / 16 |
| Runs with a brand-domain site: filter in that batch | 8 / 16 |
| Individual first-batch strings with an indicator | 42 / 50 |
| Runs with a recorded tool event before the first search | 0 / 16 |

In T3 and L2, both replicates listed an American Academy of Dermatology query first, alongside branded queries in the same batch. String order within a batch does not establish execution order.

| ID | Prompt summary | Search actions, runs 1 / 2 | First-batch brand site filter, runs 1 / 2 |
| --- | --- | ---: | --- |
| T1 | Brightening cosmetics | 4 / 5 | Yes / Yes |
| T2 | Brightening lotion | 2 / 4 | No / No |
| T3 | Cosmetics for oily, blemish-prone skin in one's forties | 7 / 6 | Yes / Yes |
| T4 | Same profile with brightening specified | 7 / 7 | Yes / Yes |
| L1 | Recommend lotion for oily skin | 5 / 2 | No / No |
| L2 | Search for lotion for oily skin | 7 / 6 | Yes / Yes |
| L3 | Recommend with texture, fragrance, size and budget constraints | 4 / 5 | No / No |
| L4 | Search with the same constraints | 7 / 5 | No / No |

T1 and T4 preserve the same purpose. T3 changes the goal too. L1–L4 cross two levels of detail with two verbs. The detailed lotion prompts did not consistently increase search volume.

## Method and limits

- 2026-12-29, Windows, Codex CLI, one account, eight synthetic prompts, two trials each. Model ID and per-run client version were not captured. Personalization was not independently controlled. The original runner used up to three concurrent workers for L and two for T. Replicate numbers identify planned slots, not completion order.
- Each turn ran in a fresh temporary directory with live web search configured and no project-specific FAIR integration added. This measures the host's behavior. No FAIR intervention was tested.
- We counted 83 completed web search actions carrying 123 query strings across all runs. A search action can contain multiple strings. We excluded page opens and in-page finds. We inspected completed tool events in log order, excluding messages and errors. No prior tool event was recorded in these runs. Internal retrieval, concurrent operations and undisclosed context are outside our view.
- The published extract contains first batches, per-run totals, the number of earlier recorded tool events, unique hosts from answer links and a manually transcribed first product label. The label is descriptive, not a ranking or endorsement. We omitted full answers, raw logs, device identifiers and account details. Later query totals come from the original logs and cannot be independently reconstructed from first batches alone.
- The indicator list was built **after** reading the queries. It uses case-insensitive substrings for explicit brand names and domains. A retail marketplace or professional association alone does not qualify. Inspect the strings and challenge the coding. The list is specific to this sample.
- **We did not measure advertising.** These logs reveal neither advertising contracts nor ad exposure, the reason a name was chosen, the internal order of indexes, or the effect on unmentioned competitors. The study does not establish undisclosed promotion. Results cannot be generalized to ChatGPT, other models or other markets.

## Reproduce the analysis

Run from the repository root with Python 3.12. The default analysis reads the saved extract, prints matches per string and computes counts offline.

```sh
python research/cosmetics-ko/audit.py
python -m unittest discover -s tests
```

To collect a **new** sample, first review the prompts. The following command sends T1 to an authenticated Codex CLI, enables live web search and may consume credits. Run only in a dedicated test profile. It prints the first batch and counts without saving raw answers. Review output for private details before sharing.

```sh
python research/cosmetics-ko/audit.py --live T1
```

Repeat each ID twice for a comparable design. Report client and model versions, language, date, settings, failed turns and any unmatched brand terms. Keep new results separate. A useful next test would compare unrestricted first queries with feature-only first queries, holding the product requirements constant and measuring new eligible candidates.
