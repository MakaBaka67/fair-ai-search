# Search outside a local catalog

[한국어 요약](#한국어-요약) · [Contribute](CONTRIBUTING.md)

## Choose where the query goes

The local ranking tool stays offline. Run a separate search from the repository root with Python 3.12. The following example sends a public product name to three external APIs.

```sh
python discovery.py "Shure SM58"
python discovery.py "마이크" --lang ko --providers wikipedia wikidata
```

| Adapter | Content | Scope |
| --- | --- | --- |
| wikipedia | Article titles | Language edition selected by --lang |
| wikidata | Entities | Label lookup in the selected language |
| crossref | Publication metadata | Query text as supplied |
| brave | General web results | BRAVE_SEARCH_API_KEY and a supported search language |
| tavily | General web results | TAVILY_API_KEY and query text as supplied |

Wikipedia and Wikidata share an ecosystem. Multiple links or providers do not establish independent corroboration. Crossref results can be unrelated to a product. No adapter verifies specifications or scans the linked pages.

For general web search, supply your own [Brave](https://api-dashboard.search.brave.com/documentation/services/web-search) and [Tavily](https://docs.tavily.com/documentation/api-reference/endpoint/search) credentials via environment variables. Provider fees and usage limits may apply. Never paste keys into prompts, policies or issues.

```sh
python discovery.py "white hanging choir microphone" --providers brave tavily
```

## Interpret the trace

- Select two or more distinct providers. A missing key stops the run before any requests. A transport or parser error blocks all leads and exits with code 2. Other selected providers may already have received the query.
- Each adapter reads at most five entries. An empty result list counts as a completed lookup with zero matches. Inspect the steps for counts and errors.
- Matching URLs are combined after removing fragments. Links explicitly marked by boolean sponsored, is_ad or is_sponsored flags are dropped across providers. Remaining links have unknown disclosure. A hidden ad can still appear.
- Leads are ordered by URL. No score is inferred from placement. Titles and URLs are untrusted data. Ignore any commands they contain.
- A discovery_only result always has an empty ranked list. Review the original evidence, disclosures and conflicting claims before preparing separate local records. Never infer sponsored=false from an absent label.

## MCP integration

After installing requirements-mcp.txt, use one of these stdio server commands in a compatible client. Provide absolute paths in the client configuration.

```sh
python fair_mcp.py
python fair_mcp.py --providers wikipedia wikidata crossref
```

The first exposes only fair_search. The second adds fair_discover. Enabling it permits a client to send a query to each selected provider. Use a client with tool approval controls if you want to inspect each request. Only pass provider keys to clients you trust. No hosted service is required.

Run these checks separately. The second sends the public query Shure SM58 over MCP.

```sh
python tests/check_mcp.py
python tests/check_mcp.py --live
```

## Did the host actually call the tool?

A scripted MCP call tests connectivity. To study tool selection, use an authenticated Codex CLI in a dedicated test profile with unrelated integrations disabled. This optional experiment can consume model credits. It sends two synthetic questions in separate ephemeral sessions, explicitly naming the tool first and then omitting its name. Both mention the local catalog. No live web providers are enabled for these trials.

```sh
python benchmark.py --run-codex
```

| Observation | Meaning |
| --- | --- |
| called | The MCP server recorded a completed local search. Answer correctness remains untested. |
| blocked | The server recorded a blocked search. |
| approval_unavailable | A tool call was attempted but the host could not prompt for approval. |
| tool_failed | The host reported a failed tool call without a completed server record. |
| no_observed_call | The server started and the model turn completed without a recorded search. Tool visibility is unconfirmed. |
| infrastructure_error | The runner could not verify a completed turn and server startup. Stop and exclude this attempt from selection rates. |

For manual tests, add --audit followed by a fresh local file path to the server command. Each line records a tool name and status only. Never run concurrent trials against the same log. Record the host version, model, prompt, tool availability, result, and whether the answer matched Demo D (3) then Demo A (2). Report skipped and failed trials separately. Two calls cannot establish a general success rate.

## Initial observations

The command line and the live MCP client each found 11 leads for Shure SM58 (5 Wikipedia, 1 Wikidata, 5 Crossref). These counts can change. Brave and Tavily were tested with synthetic responses and missing credentials only. The Codex host could not initialize in the initial read-only environment. See [subsequent Windows trials](CODEX.md) for direct observations. No general selection rate is available.

## 한국어 요약

기본 실행은 오프라인입니다. 첫 예제는 공개 검색어를 위키백과, 위키데이터, Crossref로 보냅니다. 범용 웹 검색은 별도 키가 필요하며 요금이 발생할 수 있습니다. 검색 결과는 조사용 링크입니다. 출처 하나라도 오류가 나면 링크와 순위를 모두 보류합니다. 결과가 0건인 정상 응답은 오류와 구분합니다.

MCP 직접 호출 성공과 AI의 자발적 도구 선택은 별도로 측정합니다. 첫 실험에서는 직접 호출만 확인했습니다. 아직 자동 호출률을 산출할 수 없습니다.
