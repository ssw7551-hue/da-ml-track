# da-ml-track

DA/ML 학습 사이트의 빌드 코드와 원본이야. 사이트는 claude.ai 아티팩트로 배포해.
- 아티팩트: https://claude.ai/artifact/6rr9Yq7zEezBunkc5jNHY6 (현재 Version 92)
- 예제 데이터는 한국 금융·공공 데이터(K-데이터)의 스키마를 본뜬 **생성 데이터**야. 수치를 실제 시장 수치로 쓰면 안 돼.

## 폴더
| 폴더 | 내용 |
|---|---|
| `site/` | 배포 원본: `index.html`(개념 카드 RAW·실습 CODE·튜터) + `book/q1~q8.json`(1~8권 본문) + `book/img/`(그림) |
| `text/` | 교재에 넣는 쉬운 설명(`qN.txt`: 이럴 때 써요·쉽게 말하면·코드 따라가기, `qN_math.txt`: 수식 말풀이, `glossary.txt`: 함수 풀이)과 분석법 모음집 원고(`methods/`) |
| `kdata/` | K-데이터 생성기(`kdata.py`), 절 코드 실행·출력 채우기(`build.py`의 `run_body`, `build`), 숫자 대조(`numcheck.py`) |
| `code/` | 버전별 변경 스크립트. 최근 것은 `v83_pf.py`(절 본문) · `v83_apply.py`(적용, v82 원본이 `v83/base/`에 있어야 함), 그 전은 `v81_rules.py`(치환 규칙) · `v81_apply.py` · `v81_fix_out.py` · `v81_verify.py` |
| `test/` | Playwright 화면 테스트(`t_q1.js`, 전 절 점검 `t_v84.js` 등)와 절 id 목록 |
| `data/` | 포폴 주제 3개의 연습용 CSV(교육용 가상). `kdata/make_pfdata.py`가 만들어 |
| `proto/` | 3·4권 작업 때 쓴 초안 |
| `docs/` | 버전별 라이브 sha(`live_sha_vNN.txt`) |

## 준비
```bash
python3 -m venv denv && denv/bin/pip install -r requirements.txt
npm i playwright   # 화면 테스트용
```
스크립트는 저장소 루트에서 실행한다고 가정해(상대 경로 `site/`, `kdata/` 등).

## 자주 하는 일
- **지금 쓰는 전체 빌드(v103부터):** 여러 번 돌려도 결과가 같아.
  ```bash
  python3 code/v94_book.py && python3 code/v96_reg.py && python3 code/v103_code.py && denv/bin/python code/v105_type.py && python3 code/v93_ui.py && denv/bin/python code/v99_exam.py && denv/bin/python code/v113_papers.py && python3 code/v118_learn.py && python3 code/v119_tutor.py && python3 code/v120_xlearn.py && python3 code/v121_split.py && python3 code/v122_split2.py && python3 code/v123_mock.py && python3 code/v124_coach.py && python3 code/v125_note.py
  denv/bin/pip install sqlglot && denv/bin/python code/check_code_pairs.py '^q1-'   # SQL과 파이썬 답을 나란히 출력
  ```
  긴 글 나누기(필수 31개 `code/v121_split.py`, 선택 32개 `code/v122_split2.py`): 나누는 소제목·편 제목·준비 코드는 두 파일에서 고치고, `node test/t_split.js <너비> flow|all:1/2`로 점검해.
  필기 미니 모의고사 42문제는 `text/exam/mock.md`에서 고쳐. `denv/bin/python code/check_mock.py`가 답을 다시 계산해서 확인하고, `code/v123_mock.py`가 `site/exam/mock.json`과 화면을 만들어. 화면 점검은 `node test/t_mock.js <너비>`야.
  채점(맞았어요·반쯤·틀렸어요와 까닭, AI 채점), 글 끝의 '한 줄로 설명해 봐요', 저절로 쌓이는 학습 기록은 `code/v124_coach.py`에서 고쳐. 날마다의 기록은 계정의 `ans-log-<연-월>` 문서에 하루 한 칸씩 쌓여. 점검은 `node test/t_coach.js <너비>`야.
  필기 한 장 노트 10장은 `text/exam/note.md`, 권마다 실력 확인 24문제는 `text/level.md`에서 고쳐. `denv/bin/python test/check_note.py`가 숫자를 다시 계산하고, `code/v125_note.py`가 `site/exam/note.json`과 화면을 만들어. 필기 글은 모두 노트 한 장에 들어가야 빌드가 돼. 점검은 `node test/t_note.js <너비>`야.
  '직접 치기'·'가리고 써 보기'·코딩테스트 문제(1~8권, 3권부터 표시는 `code/typ_auto.py`의 규칙으로)는 `code/v105_type.py`의 `BOOKS`·`COPY`·`PRE`와 `text/ct/q<권>.md`에서 고쳐. 채점은 `denv/bin/python code/check_ct.py`, 화면은 `node test/t_type.js <너비> "" <권>`.
  코드 짝은 `text/code/`에 있어: `sql.md`(붙일 SQL), `py.md`(붙일 파이썬), `fix.md`(고칠 코드), `steps.md`(실습 탭).
- **논문 읽기(v113부터):** 글은 `text/papers/NN-*.md`(코드 40줄 이내, 코딩테스트 1문제, 면접 질문 1개와 답 3문장), 교재 '심화 보기'에 붙는 요약은 `text/papers/links.md`(논문 글이 없는 논문은 `원문`으로 적고 링크를 달아), 포폴 트랙에 붙는 주제는 `text/papers/topics.md`, 그 주제의 따라 치기는 `text/papers/practice.md`(코드는 `data/`를 읽어), 그림은 `kdata/figs_papers.py`와 `kdata/figs_pf.py`야. 논문 원문·그림은 저장소에 넣지 않고, 숫자는 표 번호와 함께 적어. 화면은 `node test/t_papers.js 1280`으로 봐.
- **교재 설명·모음집 고치기(v85 방식):** `text/`를 고친 뒤 차례로 실행해. 늘 v84 본문(커밋 `1ca231d`)에서 다시 만들어서 여러 번 돌려도 결과가 같아. `site/`를 직접 고치면 다음 실행 때 사라져.
  ```bash
  denv/bin/python code/v85_methods.py     # 모음집 코드 실행 → site/book/methods.json
  python3 code/v85_apply.py 1 2 3 4 5 6 7 8 && python3 code/v85_check.py 1
  python3 code/v85_ui.py                  # 화면 → site/index.html
  node test/t_v85.js 390 0 1              # 화면 테스트(너비 조각 조각수)
  ```
- **문구 일괄 치환(v81 방식):** `code/v81_rules.py`에 규칙 추가 → `denv/bin/python code/v81_apply.py` → `denv/bin/python code/v81_fix_out.py`(apply 뒤에 꼭 다시 실행).
  - 주의: `v81_apply.py`는 v80 원본(`v81/site_v80_backup`, 저장소에 없음)에서 다시 만들어. 새 작업은 현재 `site/`를 원본으로 삼는 새 스크립트로 하는 게 안전해.
- **출력 재실행 대조:** `denv/bin/python code/v81_verify.py`
- **화면 테스트:**
  ```bash
  (cd site && python3 -m http.server 8765) &
  node test/t_q1.js book q1-center q2-ratio     # 책 모드
  node test/t_q1.js concept q1-sqlreview         # 개념 카드 모드
  ```
  마지막 줄 `checked N bad M`에서 M이 0이면 통과(390·1280px 넘침, 깨진 그림, JS 오류).

## 배포 순서
1. 라이브 파일을 받아 `docs/live_sha_vNN.txt`(직전 버전)와 sha가 같은지 확인해. 다르면 누가 고친 거라 먼저 합쳐.
2. `site/index.html`을 페이지로, `site/book/*.json`을 files로 publish.
3. 새 sha를 `docs/live_sha_v(NN+1).txt`로 남기고 커밋.
