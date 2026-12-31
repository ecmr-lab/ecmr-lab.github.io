# ECMR Lab 홈페이지

내용은 모두 `data` 폴더에 있습니다. 파일을 고치고 저장(Commit)하면 몇 분 안에 홈페이지와 CV(웹, PDF, Word)가 함께 바뀝니다.

## 무엇을 바꾸려면 어디를 고치나요

| 바꿀 내용 | 파일 |
|---|---|
| CV: 경력, 수상, 특허, 인용 지표, 연락처 | `data/profile.yml` |
| 논문 | `data/publications.yml` |
| 구성원, 졸업생 | `data/members.yml` |
| 소식 | `data/news.yml` |
| 모집 공고 | `data/openings.yml` |
| 연구 소개 | `data/research.yml` |
| 강의, 장비 | `data/teaching.yml` |
| 사진 | `static/photos` 폴더에 올리고, 위 파일의 `photo`나 `image`에 파일명 입력 |
| 첫 화면 문구와 소재 그래프 | `templates/index.html` |

고치는 방법: GitHub에서 파일을 열고 연필 아이콘(Edit)을 누른 뒤, 수정하고 **Commit changes**를 누릅니다.

주의: 들여쓰기는 탭이 아닌 띄어쓰기로 맞추세요. 형식이 틀리면 새 버전이 게시되지 않을 뿐, 기존 홈페이지는 그대로 유지됩니다. 어디가 틀렸는지는 **Actions** 탭의 빨간 표시를 누르면 나옵니다.

## 처음 설치

1. 저장소의 **Settings > Pages > Source**를 **GitHub Actions**로 바꿉니다.
2. 이 폴더 안의 파일을 모두 저장소에 올립니다. `.github` 폴더가 꼭 포함되어야 합니다. Mac에서는 Finder에서 `Cmd + Shift + .`을 누르면 보입니다.
3. **Actions** 탭에서 "홈페이지 게시"가 초록색이 되면 완료입니다.

## 새 논문 자동 추가

매주 월요일 오전에 Crossref에서 교수님 ORCID가 등록된 새 논문을 찾아 **Pull requests**에 추가를 제안합니다. 확인 후 **Merge pull request**를 누르면 홈페이지와 CV에 들어갑니다. 바로 실행하려면 **Actions > 새 논문 찾기 > Run workflow**를 누릅니다.

- 먼저 **Settings > Actions > General** 맨 아래 **Allow GitHub Actions to create and approve pull requests**를 켜야 합니다. 조직(Organization) 저장소에서 이 항목이 잠겨 있으면 조직의 Settings에서 먼저 켭니다.
- Crossref에는 출판사가 ORCID를 등록한 논문만 나옵니다. 더 빠짐없이 찾으려면 openalex.org에서 무료 API 키를 받아 **Settings > Secrets and variables > Actions**에 `OPENALEX_API_KEY`라는 이름으로 저장하세요. 키를 파일에 직접 적으면 안 됩니다.
- 교신저자 표시(*)는 자동으로 알 수 없으므로 `corresponding: true`로 직접 바꿉니다.
- 저장소에 60일 동안 변경이 없으면 GitHub가 매주 실행을 멈출 수 있습니다. **Actions** 탭에서 다시 켜면 됩니다.
- 구글 스칼라는 자동 읽기를 막고 있어 인용 수와 h-index는 `data/profile.yml`의 `metrics`에서 직접 고칩니다.
