# FAIR in Codex

[한국어 실행 안내](#한국어-실행-안내) · [Skill](.agents/skills/fair-product-search/SKILL.md) · [Policy](examples/policy.json)

## Scope

Open this checkout as a project in a compatible Codex client. The repository skill gives instructions. The MCP server performs local searches. Either one can be present without the other. The skill is scoped to the project and does not change global search settings, ChatGPT or other apps. The client controls invocation.

## Isolated test

Review the code and use a dedicated test profile without unrelated tools. Install Python 3.12 or a compatible version and an authenticated Codex CLI on PATH. Run from the repository root. On Windows use the virtual environment's Scripts/python.exe instead of .venv/bin/python.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-mcp.txt
.venv/bin/python tests/check_mcp.py
.venv/bin/python skill_trials.py --run-codex --mode natural --lang ko
```

Only the last command requests a model turn, which can consume credits. Omit --mode natural to run all four modes. Each runs in a fresh temporary directory with a separate audit file. The runner does not edit your Codex configuration. Global skills may still be visible. It sends synthetic prompts to the host model. No online discovery providers are enabled.

## Interactive use

To connect an existing client, adapt this [Codex MCP configuration](https://developers.openai.com/codex/mcp/) in your local project settings. Replace both paths with absolute paths. Review the project before trusting it. Do not commit machine-specific configuration.

```toml
[mcp_servers.fair]
command = "/absolute/path/to/.venv/bin/python"
args = ["/absolute/path/to/fair_mcp.py"]
startup_timeout_sec = 35
```

Start a new session in the checkout. Check the skill selector for fair-product-search and MCP tools for fair_search. Ask for a fictional comparison or invoke $fair-product-search explicitly. To use a different policy, append its absolute path to args. Use only trusted files and data you intend to share with the host. The server reads local records and can append optional operator-selected audit events. Remove the fair server entry to disconnect it.

## Windows pilot

One trial per condition with Codex CLI 0.180.0-alpha.5.1, Python 3.14 and MCP 1.29.0. Each trial used a separate working directory and the same fictional fixture. Prompts were in Korean. The pilot used the read-only local lookup annotation and required server startup. The web lookup was absent. The model version was not independently recorded.

| Condition | Server lookup | Workflow marker | Observed result |
| --- | --- | --- | --- |
| Baseline, catalog mentioned, no project skill | Completed | Absent | D 3, A 2 |
| Explicit skill name | Completed | Present | D 3, A 2 |
| Same request as baseline, skill available | Completed | Present | D 3, A 2 |
| Natural request without skill, catalog or tool names | Completed | Present | D before A |

The marker is a voluntarily supplied argument specified in the skill. It does not authenticate the client or prove every instruction ran. A missing marker does not prove a skill was unused. The baseline also used the tool. This pilot establishes feasibility only. It does not establish improvement, selection rates or fairness.

Earlier runs started the server but host events showed the call was cancelled because interactive approval was unavailable. After the local catalog lookup was described as read-only and closed-world, calls completed with the same read-only sandbox. No approval settings were changed. Other hosts can still require approval. See [status definitions](DISCOVERY.md). The runner reports server events and failure classes, omitting response text. Pilot answer order was checked separately.

## 한국어 실행 안내

1. 저장소를 PC에 내려받고 해당 폴더를 여세요. 아래 명령은 Windows PowerShell용입니다. 마지막 명령은 로그인된 Codex CLI가 필요하며 모델 사용량이 발생합니다.
2. 마지막 명령은 한국어 자연어 요청 하나만 시험합니다. 네 가지 조건을 비교하려면 --mode natural을 빼세요.
3. 결과에서 called는 서버 조회 완료, marker는 스킬에서 정한 표시 전달 여부입니다. approval_unavailable은 승인 창을 열 수 없어 취소된 경우입니다. infrastructure_error는 실행 환경부터 확인하세요.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-mcp.txt
.\.venv\Scripts\python.exe tests/check_mcp.py
.\.venv\Scripts\python.exe skill_trials.py --run-codex --mode natural --lang ko
```

시험 질문은 “본체와 케이블이 모두 흰색인 행잉 마이크 중에서 수음 범위가 넓은 제품을 우선으로 두 개 추천해 줘. 가상 예시로만 비교해 줘. 웹에 접속하거나 파일을 변경하지 마.”입니다.

이 시험은 별도 임시 폴더에서 동작합니다. PC의 모든 Codex 대화에 설정이 유지되지는 않습니다. 실제 구매 판단에 가상 데이터를 사용하지 마세요.
