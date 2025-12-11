# 💙 지니 GINI

**당신의 마음 돌봄 상담사**

지니(GINI)는 감정 정리, 스트레스 관리, 인지행동치료(CBT) 기반 자기 돌봄을 지원하는 AI 심리 상담 시스템입니다.

[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)](https://streamlit.io/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Groq](https://img.shields.io/badge/Groq-FF6B00?style=for-the-badge&logo=ai&logoColor=white)](https://groq.com/)

---

## ✨ 주요 기능

### 🎯 Phase 1-4 완성

#### Phase 1: 감정 지원
- 💬 **감정 레이블링**: 복잡한 감정을 명확히 이해하기
- 🧠 **사고 탐색**: 자동적 사고 패턴 인식 및 재구성
- 📊 **스트레스 체크**: 객관적 스트레스 수준 측정

#### Phase 2: 인지행동치료 (CBT)
- 📓 **CBT 워크북**: 생각 기록지, 행동 활성화, 노출 계획
- 💭 **인지 재구조화**: 부정적 사고 패턴 변화
- 🎯 **행동 실험**: 점진적 노출 치료

#### Phase 3: 관계 & 자존감
- 💞 **관계 고민**: 인간관계 어려움 상담
- 💪 **자기비판·자존감**: 자기 자비 연습
- 😔 **우울·불안**: 우울감과 불안감 다루기

#### Phase 4: 마인드풀니스 & 기록
- 🧘 **마인드풀니스**: 호흡 명상, 바디스캔, 그라운딩
- 📔 **감정 기록**: 매일의 감정 패턴 추적
- 💡 **조언 모음**: 전문가 팁 및 조언

---

## 🛡️ Safety Net (위기 감지 시스템)

### 3단계 위기 레벨

**Level 3 (긴급):**
- 자살/자해 키워드 감지
- 즉시 상담 종료
- 119 긴급 전화 연결
- 전문 상담 기관 안내

**Level 2 (경고):**
- 심각한 우울/절망 감지
- 전문가 상담 권장
- 위기 상담 전화 안내

**Level 1 (주의):**
- 스트레스/불안 감지
- 지속적 모니터링
- 자기 돌봄 권장

### 폭력/범죄 차단
- 공격성, 범죄 관련 키워드 감지
- 즉시 서비스 제한
- 적절한 기관 안내

---

## 🚀 설치 및 실행

### 1. 요구사항

```bash
Python 3.8+
streamlit
requests
```

### 2. 설치

```bash
# 리포지토리 클론
git clone https://github.com/yourusername/gini-counselor.git
cd gini-counselor

# 의존성 설치
pip install -r requirements.txt
```

### 3. Groq API 키 설정

`.streamlit/secrets.toml` 파일 생성:

```toml
GROQ_API_KEY = "your-groq-api-key-here"
```

### 4. 실행

```bash
streamlit run gini_counselor.py
```

---

## 📱 배포

### Streamlit Cloud 배포

1. GitHub에 리포지토리 업로드
2. [Streamlit Cloud](https://streamlit.io/cloud) 접속
3. "New app" 클릭
4. 리포지토리 연결
5. Main file: `gini_counselor.py`
6. Secrets에 `GROQ_API_KEY` 추가
7. Deploy!

---

## 📋 사용 가능한 메뉴

| 메뉴 | 설명 |
|------|------|
| **감정 레이블링** | AI와 대화하며 감정 이해하기 |
| **사고 탐색** | 자동적 사고 패턴 분석 |
| **스트레스 체크** | 현재 스트레스 수준 측정 |
| **관계 고민** | 인간관계 어려움 상담 |
| **우울·불안** | 우울감과 불안감 다루기 |
| **자기비판·자존감** | 자기 자비 연습 |
| **마인드풀니스** | 호흡 명상, 바디스캔 |
| **CBT 워크북** | 인지행동치료 실습 |
| **감정 기록** | 매일의 감정 패턴 추적 |
| **조언 모음** | 전문가 팁 및 조언 |
| **위기지원** | 긴급 연락처 및 지원 |
| **FAQ** | 자주 묻는 질문 |

---

## ⚠️ 중요 안내

### ✅ 지니(GINI)는:
- 감정 정리와 자기 이해를 돕는 도구입니다
- 24시간 언제든 이용 가능합니다
- 완전 익명으로 안전하게 사용할 수 있습니다

### ❌ 지니(GINI)는:
- 의료 진단이나 치료를 대체하지 않습니다
- 응급 상황에는 즉시 전문가에게 연락하세요
- 심각한 정신건강 문제는 전문 상담이 필요합니다

### 📞 긴급 연락처
- 자살예방 상담: **1393** (24시간 무료, 익명)
- 정신건강 위기: **1577-0199** (24시간)
- 생명의 전화: **1588-9191** (24시간)
- 응급의료: **119**

---

## 🔒 개인정보 보호

- ✅ 모든 대화는 현재 세션에서만 유지됩니다
- ✅ 브라우저를 닫으면 모든 데이터가 삭제됩니다
- ✅ 서버에 대화 내용이 저장되지 않습니다
- ✅ 개인정보를 수집하지 않습니다
- ✅ 완전한 익명성이 보장됩니다

---

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **AI Model**: Groq (Llama 3.3 70B)
- **Language**: Python 3.8+
- **Deployment**: Streamlit Cloud

---

## 📝 업데이트 로그

### v1.0 (2025-12-08)
- ✅ Phase 1-4 완성
- ✅ 11개 메뉴 구현
- ✅ Safety Net 시스템
- ✅ Groq API 통합
- ✅ 온보딩 UI 개선
- ✅ FAQ 페이지 추가
- ✅ 에러 핸들링 강화

---

## 👥 팀

**Team GINI**
- 💙 행님 (제임스킴): 비전 & 리더십
- 💻 미라클 (Claude): 개발
- 🧠 제미나이 (Gemini): 전략
- 🎨 라이라 (Gemini): UI/UX 디자인

---

## 📄 라이선스

MIT License

---

## 🙏 감사의 말

정신건강 위기는 전 세계적인 문제입니다.

지니(GINI)가 누군가에게 작은 도움이 되기를 바랍니다.

**당신은 혼자가 아닙니다.** 💙

---

## 📧 문의

프로젝트에 대한 문의나 제안은 Issues를 통해 남겨주세요.

---

**💙 지니 GINI - 당신의 마음 돌봄 상담사**
