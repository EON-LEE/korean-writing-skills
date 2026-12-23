# 한 번에 읽히는 한국어 쓰기

`korean-clear-writing`은 한국어 기술문서와 PPT, Slack과 Teams 대화, 발표 스크립트를 각각 목적에 맞게 쓰는 Copilot 스킬입니다. 번역 투를 걷어 내되 원문에 담긴 사실과 조건은 그대로 지킵니다.

> 수정 전: 신청 절차의 간소화를 통해 대기 시간의 단축을 달성했습니다.
>
> 수정 후: 신청 절차를 간소화해 대기 시간을 줄였습니다.

## 필요한 글만 골라 요청하세요

매번 문체를 정할 필요는 없습니다. 다만 작성 가이드나 좋아하는 예문이 있다면 요청에 붙여 주세요. 개조식으로 쓸지 문단으로 풀지, 격식을 얼마나 갖출지, 어떤 말로 끝낼지 따로 지정할 수 있습니다.

```text
/korean-clear-writing 기술문서로 써 줘. 요약은 세 항목으로, 본문은 ‘한다’체로 써 줘.
/korean-clear-writing PPT 한 장에 넣을 제목과 핵심 수치만 뽑아 줘.
/korean-clear-writing 슬랙에 답장할 말만 써 줘. 동료에게 해요체로 두 문장만.
/korean-clear-writing 팀즈 채널에 올릴 공지로 써 줘. 바뀐 점부터 알려 줘.
/korean-clear-writing 이 자료로 2분 발표 스크립트만 써 줘. 격식은 갖추되 말하듯이.
```

한 번에 여러 형식을 요청해도 됩니다. 예를 들어 “첨부한 가이드를 따르되 PPT 화면은 개조식으로, 발표 대본은 말하듯이, 회의 뒤 Teams에 보낼 글은 두 줄로”라고 하면 세 부분을 나눠 씁니다. 대화문을 작성해도 메시지를 직접 보내지는 않습니다.

## 따로 지정하지 않으면 어떻게 쓰나요?

문체를 따로 고르지 않아도 됩니다. 같은 시험 결과라도 개발자에게는 비교한 방법을, 임원에게는 결정할 일을 먼저 알립니다.

| 용도 | 첫 문장이나 제목 예시 |
|---|---|
| 기술보고서 | 같은 정산 파일 20개를 두 방식으로 각각 한 번씩 변환했습니다. |
| 임원 보고 | 월말에 장비를 하루 빌려 추가로 시험할 수 있도록 대여료 8만 원을 승인해 주십시오. |
| 발표용 PPT | 정산 파일 20개를 변환하는 시간이 15분 줄었습니다 |
| 배포용 PPT | 변환 시간은 15분 줄었지만 월말에도 같은 효과가 날지는 모릅니다 |
| Slack 답장 | 네, 같은 파일로 해 보니 40분 걸리던 게 25분 만에 끝났어요. |
| Teams 채널 공지 | 정산 파일 20개를 변환하는 시간이 40분에서 25분으로 줄었습니다. |
| 발표 스크립트 | 정산 파일 스무 개를 변환하는 데 원래 사십 분이 걸렸는데요. 새 방식으로는 이십오 분 만에 끝났습니다. |

‘PPT’라고만 하면 발표용으로 보고 화면에 짧은 근거를 남깁니다. 메일로 돌려 볼 자료라면 발표자가 없어도 이해하도록 조건과 해석을 덧붙입니다. Slack과 Teams는 앱보다 대화 상대와 상황이 기준입니다. [같은 자료를 다르게 쓴 예시](skills/korean-clear-writing/assets/before-after-examples.md)와 [문체 선택 기준](skills/korean-clear-writing/references/document-patterns.md)을 참고하세요.

사용자가 지정한 문체와 양식이 있으면 그에 맞춥니다. 절차서와 운영 지침에서는 누가 어떤 순서로 무엇을 해야 하는지 밝힙니다. 검토만 요청하면 꼭 고쳐야 할 곳과 고치면 더 읽기 좋은 곳을 나눠 알려 줍니다.

## 설치하기

아래 두 방법 중 하나만 선택하세요. 이미 설치했다면 먼저 [업데이트 방법](#업데이트하기)을 확인하세요.

### GitHub CLI로 설치하기

`gh skill`을 지원하는 GitHub CLI에서 첫 번째 명령으로 내용을 살펴본 뒤 두 번째 명령으로 개인 스킬을 설치하세요. `gh skill`은 미리 보기 기능입니다.

```shell
gh skill preview EON-LEE/korean-writing-skills korean-clear-writing
gh skill install EON-LEE/korean-writing-skills korean-clear-writing --agent github-copilot --scope user
```

### 저장소에서 직접 복사하기

먼저 저장소를 복제하고 해당 폴더로 이동하세요.

```shell
git clone https://github.com/EON-LEE/korean-writing-skills.git
cd korean-writing-skills
```

기존 파일과 섞이지 않도록 설치할 폴더가 없을 때만 복사합니다.

#### Windows PowerShell

```powershell
$dest = "$HOME\.copilot\skills\korean-clear-writing"
if (Test-Path $dest) { throw "기존 스킬을 먼저 백업하고 옮겨 주세요." }
New-Item -ItemType Directory -Force "$HOME\.copilot\skills" | Out-Null
Copy-Item -Recurse .\skills\korean-clear-writing $dest
```

#### macOS 또는 Linux의 Bash

```bash
dest="$HOME/.copilot/skills/korean-clear-writing"
mkdir -p "$HOME/.copilot/skills" && mkdir "$dest" && cp -R ./skills/korean-clear-writing/. "$dest/"
```

### 설치 확인하기

Copilot CLI 대화창에서 스킬 목록을 새로 읽고 설치 경로를 확인하세요.

```text
/skills reload
/skills get korean-clear-writing
```

터미널에서는 `copilot skill list`로 목록을 봅니다. `copilot skill disable korean-clear-writing`으로 잠시 끄고 `copilot skill enable korean-clear-writing`으로 다시 켤 수 있습니다. 별도 폴더를 등록하려면 [Copilot CLI 공식 안내](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)의 `copilot skill add`를 참고하세요.

## 업데이트하기

직접 고친 파일이 있다면 먼저 스킬 폴더를 검색 경로 밖에 백업하세요.

- GitHub CLI로 설치했다면 `gh skill update korean-clear-writing`을 실행하세요.
- 직접 복사했다면 복제한 저장소에서 `git pull --ff-only`를 실행하세요. 기존 설치 폴더를 스킬 검색 경로 밖으로 옮긴 뒤 새 폴더를 복사하세요. 덮어쓰기만 하면 새 버전에서 삭제한 파일이 남습니다.

업데이트 후에는 대화창에서 설치 경로를 다시 확인하세요.

## 스킬을 수정할 때

[SKILL.md](skills/korean-clear-writing/SKILL.md)에는 기본 원칙을, [문장 규칙](skills/korean-clear-writing/references/korean-writing-rules.md)과 [예시](skills/korean-clear-writing/assets/before-after-examples.md)에는 구체적인 표현을 담았습니다. 수정한 뒤 Python 3로 파일 크기와 줄바꿈, 버전 형식, 참조 경로와 항목 번호를 검사하세요.

```shell
python scripts/validate_skill.py
```

구조 검사만으로 글이 나아졌는지는 알 수 없습니다. [평가 방법](evals/README.md)에 따라 이전 버전과 비교하고 [결과](evals/results/)를 남겨 주세요.

[출처와 적용 범위](skills/korean-clear-writing/references/source-mapping.md)에서 한국어 글쓰기 자료와 자체 편집 원칙을 구분했습니다. 절차를 다듬을 때는 ASD-STE100을, 설명 형식을 고를 때는 Andrej Karpathy의 제안을 참고했습니다. 이 스킬은 공식 표준 번역본이나 인증 도구가 아닙니다.
