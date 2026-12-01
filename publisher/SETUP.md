# book 자동 발행 설정

## 현재 상태

- 공개 저장소와 HTTPS JSON 피드가 준비되었습니다: https://raw.githubusercontent.com/uezzun/book-archive-feed/main/publisher/feed/archive.json
- 매일 09:07(한국 시간) 책 카드와 뉴스·이론을 발행 시도하고, 누락 시 09:47에 재시도합니다. 토요일에는 전시 브리핑을 추가로 생성을 생성하도록 GitHub Actions가 예약되었습니다.
- 기존 ChatGPT 자동화 세 개는 그대로 작동합니다. 이 발행기는 그 자동화의 대화를 읽지 않고, OpenAI API를 사용해 같은 편집 기준으로 **새 글**을 생성합니다.
- `OPENAI_API_KEY`를 등록하고 2026-11-30 첫 발행이 성공했습니다. 이후 일정도 GitHub Actions에서 실행됩니다.

## 1. API 키를 안전하게 등록

1. [OpenAI API 키](https://platform.openai.com/api-keys) 페이지에서 사용할 프로젝트 키를 준비합니다. ChatGPT Plus 요금과 API 사용료는 별개입니다.
2. [저장소 Actions secrets](https://github.com/uezzun/book-archive-feed/settings/secrets/actions) → **New repository secret**.
3. **Name:** `OPENAI_API_KEY`. **Secret:** 키 문자열을 붙여 넣고 저장합니다. 채팅이나 저장소 파일에는 키를 넣지 않습니다.
4. 비용 한도는 OpenAI Platform의 Usage/Billing에서 설정합니다. 기본 모델은 `gpt-6.2-sol`이며, 변경할 경우 같은 화면의 **Variables**에서 `OPENAI_MODEL`을 지정할 수 있습니다.

## 2. 첫 발행 시험

1. [Publish book archive](https://github.com/uezzun/book-archive-feed/actions/workflows/publish.yml) → **Run workflow** → `all` → 실행.
2. 두 작업 `validate`와 `publish`가 녹색인지 확인합니다. 약간의 지연이 생길 수 있습니다.
3. [피드 JSON](https://raw.githubusercontent.com/uezzun/book-archive-feed/main/publisher/feed/archive.json)을 새로고침하여 `items`에 날짜별 책·뉴스·이론·전시 항목이 생기는지 확인합니다. 새 책은 피드의 본문과 검증된 이미지 URL로 들어옵니다. 이전 PDF는 그대로 남습니다.
4. 실패하면 실행 페이지의 실패한 단계를 엽니다. 키 누락, 모델 사용 권한, 콘텐츠 형식 검증 실패, 출처 부족 등은 발행을 멈추도록 되어 있습니다. 발행 실패 시 기존 피드는 지워지지 않습니다.
5. `git push`가 권한 오류라면 [Actions 일반 설정](https://github.com/uezzun/book-archive-feed/settings/actions)에서 **Workflow permissions → Read and write permissions**를 선택합니다. 워크플로 파일에도 `contents: write`가 선언돼 있습니다.

## 3. 휴대폰 앱 연결

1. **book 1.4.7** 앱을 기존 앱 위에 업데이트 설치합니다. 피드 주소가 비어 있으면 아래 주소가 자동 등록됩니다. 다른 주소를 사용 중이면 **설정**에서 바꿉니다.
2. 기본 피드 주소:

   `https://raw.githubusercontent.com/uezzun/book-archive-feed/main/publisher/feed/archive.json`

3. 앱을 열어 동기화가 끝난 뒤 책 목록을 확인합니다. 필요하면 설정의 **지금 업데이트 확인**을 누릅니다. 책 카드와 뉴스가 열리는지 확인합니다. 이전 책 PDF도 계속 열립니다. 앱은 Android 작업 스케줄러로 주기적으로 피드를 확인합니다. 휴대폰 알림 권한을 허용해야 새 콘텐츠 알림이 뜹니다.
4. 예전 항목과 읽음·책갈피 기록은 피드 업데이트 때문에 삭제되지 않습니다. 설치된 앱 데이터는 앱 업데이트 때 유지됩니다.

## 운영 참고

- GitHub 예약 실행은 정확히 09:00에 시작된다는 보장이 없습니다. 휴대폰의 동기화 및 재알림도 절전 상태에서는 지연될 수 있습니다.
- 이 공개 저장소에 게시되는 글과 PDF는 누구나 읽을 수 있습니다. 개인적인 내용이나 비공개 자료를 발행하지 마세요.
- 웹 검색 도구가 작동하지 않거나 필수 출처·날짜·본문 조건을 통과하지 못하면 해당 실행은 실패하고 기존 피드를 보존합니다.
- AI가 제시한 URL의 실제 내용과 날짜까지 코드가 독립적으로 재검증하는 단계는 아직 없습니다. 발행 후 중요한 사실과 전시 일정을 직접 확인해야 합니다.
- 기존 ChatGPT 자동화의 완성된 답변을 그대로 가져오지 않습니다. 앱용 콘텐츠는 별도의 API 호출로 생성합니다.
