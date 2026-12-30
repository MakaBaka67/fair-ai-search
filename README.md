# Project FAIR · Fair AI Search

**Your AI. Your Rules. Your Right to Choose.**

[English manifesto](MANIFESTO.md) · [한국어 선언문](MANIFESTO.ko.md) · [MIT](LICENSE) · [Contribute / 참여하기](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)

## Can outside interests steer ChatGPT recommendations?

**When a user states clear requirements, can an unrelated cue change which products ChatGPT considers or recommends?** We are recruiting developers and independent testers to measure when a choice changes, when it stays stable and what evidence could explain the difference.

**사용자의 조건과 무관한 요인이 ChatGPT의 검색 후보나 최종 추천을 바꿀 수 있을까요?** 제품 사양을 고정하고 브랜드명과 홍보 표시를 각각 바꿔 검증합니다. 실험 도구 개발, 결과 분석, 국가별 재현에 참여해 주세요.

[Controlled ChatGPT study #10](https://github.com/seogongteak-dotcom/fair-ai-search/issues/10) · [Trial generator #11](https://github.com/seogongteak-dotcom/fair-ai-search/issues/11) · [Paired analysis #12](https://github.com/seogongteak-dotcom/fair-ai-search/issues/12) · [International replication #9](https://github.com/seogongteak-dotcom/fair-ai-search/issues/9)

Pick an issue and comment in English or Korean. Both coding tasks work offline. We welcome null results. A response to a fictional label alone cannot establish paid influence.

## Brands were already in the first web queries

**None of the eight Korean prompts named a brand. All 16 runs included a brand name or brand domain in the first recorded web search batch.** In 8 runs, a query explicitly targeted a brand site.

| What the user asked | First query string recorded in one run |
| --- | --- |
| 미백 화장품 추천해줘. (Recommend brightening cosmetics.) | `site:beautyofjoseon.com 맑은쌀세럼 미백 알파 알부틴 쌀 가격 조선미녀 국내 광채 프로폴리스` |

**사용자는 브랜드를 지정하지 않았습니다. 16회 모두 첫 웹 검색에 보낸 질의 묶음에 이미 브랜드명이나 브랜드 도메인이 들어 있었습니다.** 이 가운데 8회는 검색어에 특정 브랜드 사이트를 지정했습니다.

This Codex CLI pilot shows how a search can start with named candidates. The records cannot establish paid placement or reveal hidden retrieval steps.

[Read the pilot](research/cosmetics-ko/README.md) · [한국어 보고서](research/cosmetics-ko/REPORT.ko.md) · [Inspect all 16 observations](research/cosmetics-ko/observations.json)

## Why we started

People increasingly ask AI assistants to find information, compare products and help them decide. When an assistant selects the shortlist, it also shapes which businesses have a chance to compete.

As AI providers enter the advertising market, we ask a simple question. **Whose interests should guide what an AI shows us?**

[OpenAI says it separates ads from answers](https://openai.com/index/testing-ads-in-chatgpt/). Our concern is structural. When a few platforms control discovery, recommendations and advertising, their commercial incentives can conflict with what users need.

## The risk

If reaching customers comes to depend on advertising budgets, a small business may never get to demonstrate a better product. Independent creators can lose access to buyers. Consumers can lose choices without ever seeing what disappeared. Over time, competition and innovation could suffer.

AI could make it easier for anyone to build a product while making it harder for anyone without capital to reach a customer.

## Five rights worth defending

1. **Fair access.** Everyone should be able to choose a way to search independently of paid placement.
2. **Choice of algorithm.** People should decide how their assistants discover and evaluate information.
3. **Opportunity to compete.** Producers of every size should have a chance to demonstrate quality and performance.
4. **Transparency.** People should be able to inspect the evidence, selection criteria and reasons for exclusion.
5. **Technical freedom.** Anyone should be free to inspect, test, modify and redistribute search algorithms.

## Our commitment

We will develop open rules, tools and tests for user-directed discovery across sources and AI systems. We will publish the core code and specifications. No mandatory central service or proprietary catalog should stand between people and their choices. That includes any service we operate ourselves.

We welcome developers, researchers, entrepreneurs, consumers and everyone who values open competition. Our goal is to protect meaningful choice as AI becomes a primary way to find information.

**Fairness · Autonomy · Independence · Rights**

> No company should have the exclusive power to decide what humanity can discover.

**Your AI. Your Rules. Your Right to Choose.**

AI가 추천한 몇 가지 후보만 보고 결정할 때, 비교할 기회조차 얻지 못한 제품은 무엇일까요? Project FAIR는 사용자가 검색 출처와 평가 기준을 직접 정하고 누락된 절차를 확인할 수 있도록 시작한 오픈소스 프로젝트입니다.

## Try it locally · 로컬 실행

The reference implementation defaults to offline operation. [Opt into web discovery and measure MCP calls](DISCOVERY.md). Run from the repository root with Python 3.12. The core needs no network, account or third-party package. All sample microphones are fictional.

```sh
python fair.py
python fair.py examples/policy.json microphone hanging
python -m unittest discover -s tests
```

예제에서 흰색 본체와 흰색 케이블은 필수입니다. 넓은 수음 범위에 3점, 긴 케이블에 2점을 줍니다. 판매량이 0인 D가 3점, A가 2점입니다. B는 협찬 자료라 제외하고 C는 흰색 케이블 정보가 없어 제외합니다. [설정](examples/policy.json)에서 긴 케이블 점수를 4로 바꾸면 A가 앞섭니다.

### Bilingual tags · 한국어와 영어 태그

Try the separate [fictional lamp catalog](examples/lamps.json) with the
[same policy](examples/lamps-policy.json) in both languages:

```sh
python fair.py examples/lamps-policy.json desk-lamp dimmable
python fair.py examples/lamps-policy.json 탁상등 밝기조절
```

Both searches return `Lamp A` as the only `ranked` ID. Its record lists
both pairs of tags. `Lamp B` matches the lamp tag but lacks the dimming tag.
Terms match whole tags (ignoring case), not translated meanings: try
`desk-lamp adjustable` and `ranked` will be empty.

두 검색 모두 `Lamp A`만 반환합니다. 자동 번역이 아니라 각 언어의 태그를
목록에 직접 넣었기 때문입니다.

## How to inspect the decision

1. Point `sources` at trusted local JSON arrays relative to the policy file. See [sample records](examples/catalog.json). Use a stable ID across sources and a traceable evidence reference.
2. Every query term must match a feature tag (case-insensitive). Required and weighted feature names match exactly. Query arguments replace the default terms.
3. Only records explicitly marked `sponsored: false` qualify. Conflicting eligible feature sets for a shared ID suspend that candidate. Duplicate evidence earns no points.
4. Each matched preference adds its positive integer weight once. Equal scores sort by ID for display. Sales, brand and source order do not add points.
5. Review `steps`, `excluded`, `records` and `points`. Missing, empty or malformed required inputs block the ranking (exit 2). A completed search can have zero matches.

## Codex skill · 사용자 지정 검색 스킬

[Try the repository skill](CODEX.md) to compare a local catalog using your own rules. [Inspect the instructions](.agents/skills/fair-product-search/SKILL.md) before enabling the integration.

이 저장소에서 스킬과 MCP를 연결하면, 일반적인 추천 질문에 스킬이 선택되는지 시험할 수 있습니다. 예제는 가상 제품만 사용합니다. [한국어 실행 안내](CODEX.md#한국어-실행-안내)

## Optional local MCP tool

In a virtual environment run the following commands.

```sh
python -m pip install -r requirements-mcp.txt
python tests/check_mcp.py
python fair_mcp.py examples/policy.json
```

The last command waits for an MCP client on stdio. Configure a local client to launch the environment's Python with absolute paths to fair_mcp.py and your trusted policy as arguments. Call `fair_search` with `{"terms":["microphone","hanging"]}`. Treat blocked or empty results as no recommendation. Returned evidence and error details may reach your AI provider. Keep private data out of shared fixtures.

## Limits · 한계

The ranking engine trusts local labels. [Optional discovery](DISCOVERY.md) sends a query to user-selected sources and returns unverified leads. It cannot identify undisclosed sponsorship, guarantee complete coverage, or force an AI host to call a tool.

기본 모드는 로컬 자료만 평가합니다. [온라인 탐색](DISCOVERY.md)을 켜면 선택한 출처에 검색어가 전달됩니다. 검색 링크는 검토용이며 추천 점수에 반영되지 않습니다. 숨은 협찬이나 자료의 진위를 판별하거나 외부 AI의 도구 호출을 강제할 수는 없습니다.

## Contribute · 참여하기

[Find a first issue](https://github.com/seogongteak-dotcom/fair-ai-search/labels/good%20first%20issue) or [report a missing candidate](https://github.com/seogongteak-dotcom/fair-ai-search/issues/new/choose). English and Korean contributions are welcome.

[참여 안내](CONTRIBUTING.md)에서 개발 환경과 제출 절차를 확인하세요. 코드, 번역, 검색 누락 사례와 평가 기준에 대한 의견을 환영합니다.

[Roadmap](ROADMAP.md) · [Governance](GOVERNANCE.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Test runs](https://github.com/seogongteak-dotcom/fair-ai-search/actions/workflows/tests.yml)
