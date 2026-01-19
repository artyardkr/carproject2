# 1인 창업자 개발 가이드
## Solo Founder Dev Playbook — 바이브코딩 Edition

> "완벽한 코드보다 작동하는 제품이 먼저다. 단, 최소한의 원칙은 지킨다."

---

## 🎯 이 문서의 목적

- **대상:** AI(Claude, Cursor 등)와 함께 웹/앱 만드는 1인 창업자
- **목표:** 빠르게 MVP 출시 + 나중에 확장 가능한 코드
- **분량:** 핵심만 A4 3장

---

## Phase 1: MVP (지금 당장)

### 1. 코드 원칙 (딱 3개만)

```
1. 함수는 한 가지 일만 
2. 비즈니스 로직 ↔ 외부 연동 분리
3. 하드코딩 금지 (설정은 환경변수로)
```

#### 예시

```python
# ❌ BAD: 다 섞임
def register_user(data):
    if not "@" in data["email"]:  # 검증
        raise Error("Invalid email")
    user = db.execute(f"INSERT INTO users VALUES ('{data['email']}', '{data['name']}')")  # SQL
    requests.post("https://api.mailgun.com/...", {"to": data["email"]})  # 이메일
    return user

# ✅ GOOD: 분리됨
def register_user(data: UserInput) -> User:
    user = User.create(data)  # 비즈니스 로직
    user_repo.save(user)      # 저장은 별도
    email_service.send_welcome(user.email)  # 이메일도 별도
    return user
```

---

### 2. 폴더 구조 (심플하게)

```
project/
├── app/
│   ├── api/          # 라우트/엔드포인트
│   ├── services/     # 비즈니스 로직
│   ├── models/       # 데이터 모델
│   └── utils/        # 유틸리티
├── tests/            # 테스트 (핵심만)
├── .env              # 환경변수 (git 제외!)
├── .env.example      # 환경변수 예시
└── README.md
```

---

### 3. 테스트 (핵심만)

**MVP에서 테스트할 것:**
- [ ] 돈 관련 로직 (결제, 크레딧 등)
- [ ] 인증/권한
- [ ] 핵심 비즈니스 로직 1-2개

**테스트 안 해도 됨:**
- UI/프론트엔드
- 단순 CRUD
- 외부 API 연동 (수동 확인)

```python
# 핵심만 테스트
def test_payment_calculates_correct_amount():
    result = calculate_payment(price=10000, discount=0.1)
    assert result == 9000

def test_user_cannot_access_others_data():
    with pytest.raises(PermissionError):
        get_user_data(user_id=1, requester_id=2)
```

---

### 4. 보안 (필수만)

```
✅ 반드시 지킬 것
├── API 키, DB 비밀번호 → .env 파일 (git 제외)
├── 사용자 입력 → 검증 필수
├── SQL → ORM 쓰거나 파라미터 바인딩
└── 비밀번호 → 해시 저장 (bcrypt)

❌ 절대 금지
├── 코드에 비밀번호/API키 하드코딩
├── 사용자 입력 그대로 SQL에 넣기
└── HTTP (HTTPS 필수)
```

**.env 예시:**
```bash
# .env (절대 git에 올리지 말 것!)
DATABASE_URL=postgresql://user:pass@localhost/db
STRIPE_SECRET_KEY=sk_live_xxxxx
JWT_SECRET=random-long-string-here
```

**.gitignore:**
```
.env
*.log
__pycache__/
node_modules/
```

---

### 5. 에러 추적 (Sentry 무료)

```python
# 5분이면 설정 끝
import sentry_sdk
sentry_sdk.init(dsn="https://xxx@sentry.io/xxx")

# 이제 에러 나면 알림 옴
```

**왜 필요?** 유저가 "안 돼요"라고만 하면 뭐가 문제인지 모름

---

## 🤖 AI 협업 룰셋

Claude/Cursor에게 이거 주고 시작하세요:

```markdown
# 프로젝트 룰

## 코드 스타일
- Python 3.11+ / TypeScript 5+
- 타입 힌트 필수
- 함수 20줄 이하
- 변수명 명확하게 (x, temp, data 금지)

## 구조
- 비즈니스 로직은 services/ 폴더
- DB 연동은 models/ 또는 repositories/
- API 엔드포인트는 api/ 폴더
- 설정값은 환경변수 (.env)

## 규칙
- 한 함수는 한 가지 일만
- 에러는 명확한 메시지와 함께
- SQL 직접 쓰지 말고 ORM 사용
- 주석은 "왜"만 적기 (뭘 하는지는 코드로)

## 금지
- 비밀 정보 하드코딩
- any 타입 남발
- 500줄 넘는 파일
- try-except로 에러 삼키기
```

---

## Phase 2: 유저 생기면 (MAU 100+)

### 추가할 것

| 항목 | 왜? | 도구 |
|------|-----|------|
| **CI 파이프라인** | 실수로 버그 배포 방지 | GitHub Actions |
| **기본 모니터링** | 서버 죽으면 알아야 함 | UptimeRobot (무료) |
| **백업** | DB 날아가면 끝 | 클라우드 자동 백업 |
| **로깅 개선** | 문제 추적 | 구조화된 로그 |

#### 간단한 CI (GitHub Actions)

```yaml
# .github/workflows/ci.yml
name: CI
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: pytest tests/
```

---

### 기술 부채 메모

노션이나 TODO에 이렇게 적어두세요:

```markdown
## 나중에 고칠 것

### 🔴 급함 (다음 달)
- [ ] 결제 로직 리팩토링 (현재 한 파일에 300줄)
- [ ] 에러 처리 통일

### 🟡 보통 (분기 내)
- [ ] 테스트 커버리지 높이기
- [ ] 로딩 속도 개선

### 🟢 나중에
- [ ] 어드민 대시보드
- [ ] 다국어 지원
```

---

## Phase 3: 매출 발생 (MRR $1K+)

### 추가할 것

| 항목 | 왜? |
|------|-----|
| **자동 배포 (CD)** | 수동 배포 귀찮음 |
| **스테이징 환경** | 프로덕션에서 테스트 금지 |
| **알림 체계** | 결제 실패, 서버 에러 즉시 알림 |
| **정기 백업 확인** | 백업이 진짜 되는지 |

### 장애 대응 (혼자서도)

```
1. 알림 옴 (Sentry, UptimeRobot)
2. 심각도 판단
   - 서비스 전체 다운 → 즉시 대응
   - 일부 기능 문제 → 1시간 내
   - 마이너 버그 → 다음 배포
3. 롤백 또는 핫픽스
4. 원인 메모 (같은 실수 반복 방지)
```

---

## 📋 체크리스트

### MVP 출시 전

```
□ 코드
  ├─ [ ] .env에 비밀 정보 분리
  ├─ [ ] .gitignore 설정
  ├─ [ ] 핵심 로직 테스트 1개 이상
  └─ [ ] 에러 시 명확한 메시지

□ 인프라
  ├─ [ ] HTTPS 적용
  ├─ [ ] Sentry 연동
  ├─ [ ] DB 백업 설정
  └─ [ ] 도메인 연결

□ 보안
  ├─ [ ] 비밀번호 해시 저장
  ├─ [ ] SQL Injection 방어
  └─ [ ] 인증 토큰 만료 설정
```

### 유저 100명 돌파 시

```
□ [ ] CI 파이프라인 추가
□ [ ] 모니터링 (UptimeRobot)
□ [ ] 에러 알림 → 슬랙/텔레그램
□ [ ] 기술 부채 목록 작성
```

### 매출 발생 시

```
□ [ ] 스테이징 환경 구축
□ [ ] CD 파이프라인
□ [ ] 백업 복구 테스트
□ [ ] 결제 로직 테스트 강화
```

---

## 🛠 추천 스택 (2024)

### 웹앱

| 용도 | 추천 | 이유 |
|------|------|------|
| 프론트 | Next.js / Nuxt | 풀스택 가능, 배포 쉬움 |
| 백엔드 | FastAPI / Next.js API | 빠름, 타입 지원 |
| DB | Supabase / PlanetScale | 무료 티어, 관리 필요 없음 |
| 인증 | Supabase Auth / Clerk | 직접 만들지 마세요 |
| 결제 | Stripe / 토스페이먼츠 | 문서 좋음 |
| 배포 | Vercel / Railway | 무료~저렴, 쉬움 |
| 에러 | Sentry | 무료 티어 충분 |

### 앱

| 용도 | 추천 |
|------|------|
| 크로스플랫폼 | Flutter / React Native |
| 백엔드 | Supabase / Firebase |

---

## 💡 마인드셋

```
MVP 단계에서 기억할 것:

1. "완벽한 코드" < "작동하는 제품"
2. 유저 0명일 때 최적화 = 시간 낭비
3. 기술 부채는 OK, 단 기록해둘 것
4. 보안만큼은 처음부터 제대로
5. AI가 만든 코드도 내 책임
```

---

## 🔗 참고 자료

- [Supabase 시작하기](https://supabase.com/docs)
- [Vercel 배포 가이드](https://vercel.com/docs)
- [Sentry 설정](https://docs.sentry.io/)
- [Stripe 한국 가이드](https://stripe.com/docs)

---

<div align="center">

**"Ship fast, fix later, but never skip security."**

*빨리 출시하고, 나중에 고치되, 보안만큼은 절대 스킵하지 마라.*

</div>
