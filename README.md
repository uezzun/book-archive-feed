# book archive feed

이 저장소는 Android 앱 `book`의 별도 콘텐츠 발행기입니다. 기존 ChatGPT 자동화 세 개와는 독립적으로 실행합니다.

- 매일 09:00 KST: 이론서 해설 PDF, 현대미술 뉴스와 이론
- 토요일 09:00 KST: 주간 주요 전시
- 앱 피드: https://raw.githubusercontent.com/uezzun/book-archive-feed/main/publisher/feed/archive.json

API 키를 채팅이나 저장소 파일에 기록하지 마세요. GitHub Settings → Secrets and variables → Actions → New repository secret에서 `OPENAI_API_KEY`를 등록하세요. 설정 후 Actions → Publish book archive → Run workflow로 시험 발행합니다.

콘텐츠와 PDF는 공개 저장소의 파일이므로 누구나 볼 수 있습니다. GitHub Actions 예약 실행은 부하에 따라 09:00 정각보다 지연될 수 있습니다. 앱의 설정에서 위 피드 URL을 저장한 뒤 지금 업데이트 확인을 누르면 새 항목이 병합됩니다.

자세한 운영 및 검증 방법은 `publisher/SETUP.md`를 참고하세요.
