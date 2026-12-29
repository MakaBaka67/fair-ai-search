# Contributing to Project FAIR

[한국어 안내](#한국어-안내) · [Roadmap](ROADMAP.md) · [Decisions](GOVERNANCE.md) · [Community standards](CODE_OF_CONDUCT.md)

## Your first contribution

Try a [good first issue](https://github.com/seogongteak-dotcom/fair-ai-search/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). You can also report a missing result, translate an example, or review a proposed ranking rule. English and Korean are welcome. Check for existing work and comment to coordinate. No assignment is needed.

1. Fork the repository on GitHub. Replace YOUR-USERNAME below with your account name.
2. Run the offline example and tests from the repository root with Python 3.12.

```sh
git clone https://github.com/YOUR-USERNAME/fair-ai-search.git
cd fair-ai-search
git switch -c test/source-order
python fair.py
python -m unittest discover -s tests -v
```

The demo ranks D ahead of A. B and C are excluded for different reasons. Try changing the weight of long-cable to 4 in a local copy of the policy and check the points. Avoid committing experiments unrelated to your change.

For MCP changes, use a virtual environment and run both commands below. The install needs internet access. The tests use local processes.

```sh
python -m pip install -r requirements-mcp.txt
python tests/check_mcp.py
```

## Submit a change

- For changes to ranking, discovery or default policy, open a proposal first. Give an example where the current rule fails and describe who might lose visibility under your proposed rule.
- Keep each pull request focused. Add a regression test for behavior changes. Use synthetic or redistributable records and remove personal information, credentials and local paths from logs.
- Review your diff. Stage only the intended files, commit, and push your branch to your fork. Open a pull request against this repository's main branch. Link the issue, list the checks you ran and explain any skipped checks.
- A maintainer reviews the change. A passing test run alone does not merge it. Respond to feedback by pushing to the same branch.
- Contribute only material you may share under the [MIT license](LICENSE).

## 한국어 안내

1. 처음이라면 [첫 기여 과제](https://github.com/seogongteak-dotcom/fair-ai-search/labels/good%20first%20issue)에서 하나를 골라 댓글을 남겨 주세요. 한국어로 참여해도 됩니다.
2. 저장소를 포크한 뒤 위 명령으로 작업 브랜치를 만들고 예제와 테스트를 실행하세요. 문서 수정, 번역, 누락 사례 제보도 환영합니다.
3. 추천 기준을 바꾸려면 먼저 이슈에 변경 전후의 결과와 불리해질 수 있는 사례를 함께 적어 주세요.
4. 개인정보를 지운 예제와 테스트 결과를 첨부해 원본 저장소의 main 브랜치로 PR을 보내 주세요. 관리자가 검토한 뒤 병합합니다.
