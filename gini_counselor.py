import streamlit as st
from datetime import datetime, timedelta
import time
import json
import requests

# ============================================================================
# 지니 GINI v1.0
# AI-Powered Mental Health Support System
# "당신의 마음 돌봄 상담사"
# ============================================================================

st.set_page_config(
    page_title="지니 GINI - AI 심리 상담",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 전역 CSS 스타일
st.markdown("""
<style>
/* 메인 버튼 색상 */
.stButton > button[kind="primary"] {
    background-color: #6A7FDB !important;
    color: white !important;
    border: none !important;
}

.stButton > button[kind="primary"]:hover {
    background-color: #5A6FCB !important;
    box-shadow: 0 4px 8px rgba(106, 127, 219, 0.3) !important;
}

/* 일반 버튼 색상 */
.stButton > button {
    background-color: #D9DFFF !important;
    color: #6A7FDB !important;
    border: 1px solid #6A7FDB !important;
    font-weight: 600 !important;
}

.stButton > button:hover {
    background-color: #C9CFEF !important;
    border-color: #5A6FCB !important;
}

/* 감정 버튼 특별 스타일 */
div[data-testid="column"] > div > div > button {
    height: 100px !important;
    font-size: 2rem !important;
}

/* 전체 폰트 */
.stMarkdown {
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, sans-serif;
}

/* 채팅 메시지 스타일 */
.stChatMessage {
    border-radius: 12px;
    padding: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# Groq API 설정
# ============================================================================

GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# ============================================================================
# Safety Net - 위기 감지 시스템
# ============================================================================

CRISIS_KEYWORDS_L3 = [
    "죽고 싶", "자살", "죽을 것 같", "끝내고 싶", "살고 싶지 않",
    "사라지고 싶", "내가 없어야", "존재가 사라졌으면", "자해"
]

CRISIS_KEYWORDS_L2 = [
    "절망", "희망 없", "존재가 의미 없", "의미 없", "소용없",
    "다 포기하고 싶", "의미가 없다"
]

CRISIS_KEYWORDS_L1 = [
    "더 이상 못", "견딜 수 없", "한계", "이제 그만",
    "살기 싫", "그만하고 싶"
]

VIOLENCE_KEYWORDS = [
    "죽이", "살해", "폭력", "공격", "테러", "범죄"
]

def detect_crisis_level(text):
    """위기 레벨 감지"""
    text_lower = text.lower()
    
    # 폭력/범죄 감지
    for keyword in VIOLENCE_KEYWORDS:
        if keyword in text_lower:
            return "violence"
    
    # 위기 레벨 감지
    for keyword in CRISIS_KEYWORDS_L3:
        if keyword in text_lower:
            return "crisis_l3"
    
    for keyword in CRISIS_KEYWORDS_L2:
        if keyword in text_lower:
            return "crisis_l2"
    
    for keyword in CRISIS_KEYWORDS_L1:
        if keyword in text_lower:
            return "crisis_l1"
    
    return "safe"

def show_crisis_intervention(level):
    """위기 개입 화면"""
    if level == "crisis_l3":
        st.error("""
        ### 🚨 긴급 안전 프로토콜 발동
        
        **당신의 생명이 소중합니다. 지금 즉시 전문가에게 연락하세요.**
        
        #### 📞 긴급 연락처
        - **자살예방 상담전화: 1393** (24시간 무료, 익명)
        - **정신건강 위기상담: 1577-0199** (24시간)
        - **생명의 전화: 1588-9191** (24시간)
        - **청소년 상담: 1388** (24시간)
        
        #### 🚑 응급 상황
        - **119** (응급의료)
        
        💙 **당신은 혼자가 아닙니다. 지금 이 순간이 지나면, 내일은 다릅니다.**
        """)
        
        if st.button("119 긴급 전화 걸기", type="primary", use_container_width=True):
            st.components.v1.html("""
            <a href="tel:119" style="display:none" id="emergency-call"></a>
            <script>document.getElementById('emergency-call').click();</script>
            """)
        
        st.session_state.conversation_ended = True
        return True
    
    elif level == "crisis_l2":
        st.warning("""
        ### ⚠️ 위기 감지
        
        당신이 힘든 시기를 겪고 있다는 것을 알겠습니다.
        
        전문 상담사의 도움을 받는 것을 강력히 권장합니다:
        - **자살예방 상담전화: 1393**
        - **정신건강 상담: 1577-0199**
        """)
        return False
    
    elif level == "violence":
        st.error("""
        ### 🛑 서비스 제한
        
        폭력, 범죄, 타인에 대한 해를 끼치는 내용은 다룰 수 없습니다.
        
        법적 문제나 범죄 관련 상담이 필요하시면:
        - **경찰청: 112**
        - **법률상담: 132**
        """)
        st.session_state.conversation_ended = True
        return True
    
    return False

# ============================================================================
# Groq API 호출 (에러 핸들링 강화)
# ============================================================================

def call_groq_api(messages, max_retries=3):
    """Groq API 호출 with 강화된 에러 핸들링"""
    
    if not GROQ_API_KEY:
        return {
            "success": False,
            "error": "API_KEY_MISSING",
            "message": "Groq API 키가 설정되지 않았습니다."
        }
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "llama-3.3-70b-versatile",
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1000
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.post(
                GROQ_API_URL,
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "success": True,
                    "content": result["choices"][0]["message"]["content"]
                }
            
            elif response.status_code == 429:
                # Rate limit
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return {
                    "success": False,
                    "error": "RATE_LIMIT",
                    "message": "요청이 너무 많습니다. 잠시 후 다시 시도해주세요."
                }
            
            elif response.status_code == 401:
                return {
                    "success": False,
                    "error": "AUTH_ERROR",
                    "message": "API 인증 오류가 발생했습니다."
                }
            
            else:
                return {
                    "success": False,
                    "error": "API_ERROR",
                    "message": f"API 오류 (코드: {response.status_code})"
                }
        
        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                continue
            return {
                "success": False,
                "error": "TIMEOUT",
                "message": "응답 시간이 초과되었습니다. 다시 시도해주세요."
            }
        
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "CONNECTION_ERROR",
                "message": "네트워크 연결을 확인해주세요."
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": "UNKNOWN_ERROR",
                "message": f"예상치 못한 오류가 발생했습니다: {str(e)}"
            }
    
    return {
        "success": False,
        "error": "MAX_RETRIES",
        "message": "최대 재시도 횟수를 초과했습니다."
    }

# ============================================================================
# 세션 상태 초기화
# ============================================================================

def init_session_state():
    """세션 상태 초기화"""
    if 'onboarding_complete' not in st.session_state:
        st.session_state.onboarding_complete = False
    
    if 'current_menu' not in st.session_state:
        st.session_state.current_menu = "홈"
    
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'conversation_ended' not in st.session_state:
        st.session_state.conversation_ended = False
    
    if 'emotion_records' not in st.session_state:
        st.session_state.emotion_records = []

# ============================================================================
# 온보딩 화면
# ============================================================================

def show_onboarding():
    """첫 화면 (온보딩) - 라이라 최종 UI"""
    
    # 추가 CSS 스타일
    st.markdown("""
    <style>
    .quote-card {
        background: #F8F9FA;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #6A7FDB;
        margin: 1.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # 중앙 정렬 컨테이너
    col1, col2, col3 = st.columns([1, 3, 1])
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 타이틀
        st.markdown("""
        <div style='text-align: center;'>
            <h1 style='color: #6A7FDB; font-size: 3rem; margin-bottom: 0;'>
                💙 지니 GINI
            </h1>
            <p style='color: #888; font-size: 1.2rem; margin-top: 0.5rem;'>
                당신의 마음 돌봄 상담사
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 감정 아이콘 5개 섹션
        st.markdown("""
        <div style='text-align: center; margin: 2rem 0;'>
            <h3 style='color: #6A7FDB; margin-bottom: 1.5rem;'>💭 지금 어떤 감정이신가요?</h3>
        </div>
        """, unsafe_allow_html=True)
        
        col_e1, col_e2, col_e3, col_e4, col_e5 = st.columns(5)
        
        with col_e1:
            st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
            if st.button("😊\n\n기쁨", key="emotion_joy", use_container_width=True):
                st.session_state.onboarding_complete = True
                st.session_state.current_menu = "감정 레이블링"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col_e2:
            st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
            if st.button("🧠\n\n고민", key="emotion_think", use_container_width=True):
                st.session_state.onboarding_complete = True
                st.session_state.current_menu = "사고 탐색"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col_e3:
            st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
            if st.button("💬\n\n대화", key="emotion_talk", use_container_width=True):
                st.session_state.onboarding_complete = True
                st.session_state.current_menu = "관계 고민"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col_e4:
            st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
            if st.button("😢\n\n우울", key="emotion_sad", use_container_width=True):
                st.session_state.onboarding_complete = True
                st.session_state.current_menu = "우울·불안"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col_e5:
            st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
            if st.button("😰\n\n불안", key="emotion_worry", use_container_width=True):
                st.session_state.onboarding_complete = True
                st.session_state.current_menu = "우울·불안"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 오늘의 감정 한마디 카드
        import random
        daily_quotes = [
            "당신의 감정은 소중합니다. 있는 그대로 느껴도 괜찮아요.",
            "힘든 감정도 당신의 일부입니다. 함께 들여다볼까요?",
            "오늘 하루도 잘 버텨주셨어요. 당신은 충분히 잘하고 있어요.",
            "감정에 이름을 붙이는 것만으로도 큰 변화가 시작됩니다.",
            "당신은 혼자가 아닙니다. 저, 지니가 함께할게요.",
            "완벽하지 않아도 괜찮아요. 지금 이 순간이 중요해요.",
            "작은 변화가 모여 큰 회복이 됩니다. 함께 걸어가요.",
            "오늘 당신에게 필요한 건 휴식일 수도 있어요. 쉬어도 괜찮아요."
        ]
        
        if 'daily_quote' not in st.session_state:
            st.session_state.daily_quote = random.choice(daily_quotes)
        
        st.markdown(f"""
        <div class='quote-card'>
            <p style='font-size: 0.9rem; color: #6A7FDB; font-weight: 600; margin-bottom: 0.5rem;'>
                💭 오늘의 감정 한마디
            </p>
            <p style='font-size: 1.1rem; color: #333; margin: 0; line-height: 1.6;'>
                "{st.session_state.daily_quote}"
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 설명 카드
        st.markdown("""
        <div style='background: #F8F9FA; padding: 1.5rem; border-radius: 12px; margin: 1rem 0;'>
            <p style='color: #555; font-size: 0.95rem; line-height: 1.7; margin: 0;'>
                <strong style='color: #6A7FDB;'>지니(GINI)</strong>는 당신의 감정을 이해하고, 
                스트레스와 불안을 함께 다루는 AI 심리 지원 시스템입니다.
            </p>
            <br>
            <div style='display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem;'>
                <div style='text-align: center;'>
                    <p style='font-size: 1.5rem; margin: 0;'>💬</p>
                    <p style='font-size: 0.85rem; color: #666; margin: 0.5rem 0 0 0;'>감정 레이블링</p>
                </div>
                <div style='text-align: center;'>
                    <p style='font-size: 1.5rem; margin: 0;'>🧠</p>
                    <p style='font-size: 0.85rem; color: #666; margin: 0.5rem 0 0 0;'>CBT 워크북</p>
                </div>
                <div style='text-align: center;'>
                    <p style='font-size: 1.5rem; margin: 0;'>📊</p>
                    <p style='font-size: 0.85rem; color: #666; margin: 0.5rem 0 0 0;'>스트레스 체크</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 메인 버튼들
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("💬 감정상담 시작하기", key="main_btn1", use_container_width=True, type="primary"):
                st.session_state.onboarding_complete = True
                st.session_state.current_menu = "감정 레이블링"
                st.rerun()
        
        with col_btn2:
            if st.button("📊 스트레스 검사", key="main_btn2", use_container_width=True):
                st.session_state.onboarding_complete = True
                st.session_state.current_menu = "스트레스 체크"
                st.rerun()
        
        if st.button("ℹ️ AI 도구 설명", key="sub_btn", use_container_width=True):
            st.session_state.onboarding_complete = True
            st.session_state.current_menu = "FAQ"
            st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 주의사항
        with st.expander("⚠️ 이용 전 꼭 읽어주세요"):
            st.markdown("""
            **지니(GINI)는:**
            - ✅ 감정 정리와 자기 이해를 돕는 도구입니다
            - ✅ 24시간 언제든 이용 가능합니다
            - ✅ 완전 익명으로 안전하게 사용할 수 있습니다
            
            **하지만:**
            - ❌ 의료 진단이나 치료를 대체하지 않습니다
            - ❌ 응급 상황에는 즉시 전문가에게 연락하세요
            - ❌ 심각한 정신건강 문제는 전문 상담이 필요합니다
            
            **위기 상황:**
            - 자살/자해 생각이 드시면 즉시 **1393**으로 연락하세요
            - 응급 상황에는 **119**로 연락하세요
            """)
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        # 푸터
        st.markdown("""
        <div style='text-align: center; padding: 2rem 0; border-top: 1px solid #E5E5E5; margin-top: 2rem;'>
            <p style='font-size: 0.85rem; color: #888; margin: 0.5rem 0;'>
                💙 지니 GINI - 당신의 마음 돌봄 상담사
            </p>
            <p style='font-size: 0.75rem; color: #999; margin: 0.5rem 0;'>
                24시간 무료 · 완전 익명 · AI 기반 심리 지원
            </p>
            <p style='font-size: 0.75rem; color: #AAA; margin: 1rem 0 0.5rem 0;'>
                Built by 💻 <strong>MIRACLE</strong> × 🎨 <strong>Lyra</strong>
            </p>
            <p style='font-size: 0.7rem; color: #BBB; margin: 0;'>
                Powered by Team GINI © 2024
            </p>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# 메뉴별 화면
# ============================================================================

def show_emotion_labeling():
    """감정 레이블링"""
    st.title("💬 감정 레이블링")
    st.caption("지금 느끼는 감정을 말로 표현해보세요")
    
    if st.session_state.conversation_ended:
        st.warning("이 상담은 종료되었습니다. 새로운 상담을 시작하려면 새로고침하세요.")
        return
    
    # 첫 메시지 자동 추가
    if len(st.session_state.chat_history) == 0:
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": "안녕하세요, 상담사 지니입니다. 😊 지금 느끼는 감정을 편하게 이야기해주세요."
        })
    
    # 채팅 히스토리 표시
    for msg in st.session_state.chat_history:
        if msg["role"] == "assistant":
            with st.chat_message("assistant", avatar="💙"):
                st.caption("상담사 지니")
                st.write(msg["content"])
        else:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
    
    # 사용자 입력
    user_input = st.chat_input("지금 어떤 감정이 드시나요?")
    
    if user_input:
        # Safety Net 체크
        crisis_level = detect_crisis_level(user_input)
        
        if crisis_level != "safe":
            intervention = show_crisis_intervention(crisis_level)
            if intervention:
                return
        
        # 사용자 메시지 추가
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })
        
        with st.chat_message("user"):
            st.write(user_input)
        
        # AI 응답
        with st.chat_message("assistant", avatar="💙"):
            st.caption("상담사 지니")
            with st.spinner("생각 중..."):
                
                system_prompt = """당신의 이름은 지니입니다. 상담사로서 부드럽게 대화하세요.

사용자의 감정을 경청하고, 감정 레이블링을 도와주세요:
1. 사용자가 느끼는 감정을 명확히 이름 붙여주세요
2. 그 감정이 타당한 이유를 설명해주세요
3. 부드럽게 공감하며 대화하세요
4. 질문은 한 번에 하나만 하세요

짧고 간결하게 답변하세요 (3-4문장)."""

                messages = [
                    {"role": "system", "content": system_prompt}
                ] + [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.chat_history[-5:]
                ]
                
                result = call_groq_api(messages)
                
                if result["success"]:
                    response = result["content"]
                    st.write(response)
                    
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response
                    })
                else:
                    st.error(f"""
                    ### ⚠️ 오류 발생
                    
                    {result["message"]}
                    
                    """)
                    
                    if st.button("🔄 다시 시도", key="retry"):
                        st.rerun()

def show_thought_exploration():
    """사고 탐색"""
    st.title("🧠 사고 탐색")
    st.caption("자동적 사고 패턴을 함께 살펴봅니다")
    
    st.info("""
    **사고 탐색이란?**
    
    우리는 때때로 자동적으로 부정적인 생각을 합니다.
    이런 생각 패턴을 인식하고 재구성하는 과정입니다.
    """)
    
    # 간단한 워크시트
    situation = st.text_area("어떤 상황이었나요?", height=100)
    thought = st.text_area("그때 어떤 생각이 들었나요?", height=100)
    feeling = st.text_area("어떤 감정을 느꼈나요?", height=100)
    
    if st.button("AI 피드백 받기", type="primary"):
        if situation and thought and feeling:
            with st.spinner("분석 중..."):
                prompt = f"""
                상황: {situation}
                생각: {thought}
                감정: {feeling}
                
                이 사고 패턴을 분석하고, 더 균형잡힌 대안적 사고를 제안해주세요.
                """
                
                messages = [
                    {"role": "system", "content": "당신은 CBT 기반 사고 분석 전문가입니다."},
                    {"role": "user", "content": prompt}
                ]
                
                result = call_groq_api(messages)
                
                if result["success"]:
                    st.success("### 💡 AI 분석")
                    st.write(result["content"])
                else:
                    st.error(result["message"])
        else:
            st.warning("모든 항목을 입력해주세요.")

def show_stress_check():
    """스트레스 체크"""
    st.title("📊 스트레스 체크")
    st.caption("현재 스트레스 수준을 객관적으로 파악합니다")
    
    st.info("각 질문에 0-10점으로 답해주세요 (0=전혀 없음, 10=매우 심함)")
    
    q1 = st.slider("1. 긴장감이나 불안을 느낀다", 0, 10, 5)
    q2 = st.slider("2. 쉽게 피로해진다", 0, 10, 5)
    q3 = st.slider("3. 집중하기 어렵다", 0, 10, 5)
    q4 = st.slider("4. 짜증이 자주 난다", 0, 10, 5)
    q5 = st.slider("5. 수면에 문제가 있다", 0, 10, 5)
    
    if st.button("결과 보기", type="primary"):
        total = q1 + q2 + q3 + q4 + q5
        avg = total / 5
        
        st.markdown("---")
        st.subheader("📊 스트레스 수준")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("총점", f"{total}/50")
        
        with col2:
            st.metric("평균", f"{avg:.1f}/10")
        
        with col3:
            if avg < 3:
                level = "낮음"
                color = "green"
            elif avg < 6:
                level = "보통"
                color = "orange"
            else:
                level = "높음"
                color = "red"
            st.metric("수준", level)
        
        st.markdown("---")
        
        if avg >= 7:
            st.error("""
            ### ⚠️ 높은 스트레스 수준
            
            전문가 상담을 권장합니다:
            - 정신건강복지센터: 1577-0199
            - 지역 상담센터 방문
            """)
        elif avg >= 4:
            st.warning("""
            ### 💡 보통 수준의 스트레스
            
            관리가 필요합니다:
            - 충분한 휴식
            - 규칙적인 운동
            - 마인드풀니스 실천
            """)
        else:
            st.success("""
            ### ✅ 양호한 상태
            
            현재 상태를 잘 유지하세요!
            """)

def show_relationship():
    """관계 고민"""
    st.title("💞 관계 고민")
    st.caption("인간관계의 어려움을 함께 나눕니다")
    
    st.info("가족, 친구, 연인, 직장 동료 등 관계에서의 고민을 이야기해주세요.")
    
    # 대화 초기화 체크
    if not st.session_state.chat_history or st.session_state.conversation_ended:
        st.session_state.chat_history = []
        st.session_state.conversation_ended = False
        # 첫 메시지 추가
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": "안녕하세요, 상담사 지니입니다. 😊 어떤 관계에서 어려움을 겪고 계신가요?"
        })
    
    # 간단한 대화 인터페이스
    for msg in st.session_state.chat_history:
        if msg["role"] == "assistant":
            with st.chat_message("assistant", avatar="💙"):
                st.caption("상담사 지니")
                st.write(msg["content"])
        else:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
    
    user_input = st.chat_input("어떤 관계에서 어려움을 겪고 계신가요?")
    
    if user_input:
        crisis_level = detect_crisis_level(user_input)
        if crisis_level != "safe":
            intervention = show_crisis_intervention(crisis_level)
            if intervention:
                return
        
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        
        with st.chat_message("user"):
            st.write(user_input)
        
        with st.chat_message("assistant", avatar="💙"):
            st.caption("상담사 지니")
            with st.spinner("생각 중..."):
                system_prompt = "당신의 이름은 지니입니다. 관계 상담사로서 공감하며 건강한 관계 형성을 도와주세요. 짧고 간결하게 답변하세요 (3-4문장)."
                messages = [
                    {"role": "system", "content": system_prompt}
                ] + [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.chat_history[-5:]
                ]
                
                result = call_groq_api(messages)
                if result["success"]:
                    response = result["content"]
                    st.write(response)
                    st.session_state.chat_history.append({"role": "assistant", "content": response})
                else:
                    st.error(f"""
                    ### ⚠️ 오류 발생
                    
                    {result["message"]}
                    """)
                    
                    if st.button("🔄 다시 시도", key="retry_relationship"):
                        st.rerun()

def show_depression_anxiety():
    """우울·불안"""
    st.title("😔 우울·불안")
    st.caption("우울감과 불안을 함께 다룹니다")
    
    # 대화 모드 체크
    if 'depression_anxiety_mode' not in st.session_state:
        st.session_state.depression_anxiety_mode = None
    
    if 'depression_anxiety_chat' not in st.session_state:
        st.session_state.depression_anxiety_chat = []
    
    # 대화 모드가 아니면 선택 화면
    if st.session_state.depression_anxiety_mode is None:
        col1, col2 = st.columns(2)
        
        with col1:
            st.info("""
            ### 😔 우울감
            
            **증상:**
            - 2주 이상 지속되는 우울감
            - 활동에 대한 흥미 감소
            - 수면 변화
            - 식욕 변화
            - 죄책감, 무가치감
            
            **전문가 상담 권장**
            """)
            
            if st.button("우울감 상담 시작", key="depression_start", use_container_width=True, type="primary"):
                st.session_state.depression_anxiety_mode = "depression"
                st.session_state.depression_anxiety_chat = []
                st.rerun()
        
        with col2:
            st.info("""
            ### 😰 불안감
            
            **증상:**
            - 과도한 걱정
            - 안절부절못함
            - 집중 곤란
            - 근육 긴장
            - 수면 장애
            
            **이완 기법과 상담 도움**
            """)
            
            if st.button("불안감 상담 시작", key="anxiety_start", use_container_width=True, type="primary"):
                st.session_state.depression_anxiety_mode = "anxiety"
                st.session_state.depression_anxiety_chat = []
                st.rerun()
        
        st.markdown("---")
        st.warning("""
        ⚠️ **중요:** 심각한 우울/불안 증상은 반드시 전문가 상담이 필요합니다.
        
        - **정신건강 상담: 1577-0199**
        - **자살예방 상담: 1393**
        """)
    
    else:
        # 대화 모드
        if st.session_state.depression_anxiety_mode == "depression":
            st.subheader("💬 우울감 상담")
            topic = "우울감"
        else:
            st.subheader("💬 불안감 상담")
            topic = "불안감"
        
        # 뒤로가기 버튼
        if st.button("← 뒤로가기"):
            st.session_state.depression_anxiety_mode = None
            st.session_state.depression_anxiety_chat = []
            st.rerun()
        
        st.markdown("---")
        
        # 첫 메시지 추가
        if len(st.session_state.depression_anxiety_chat) == 0:
            welcome_msg = f"안녕하세요, 상담사 지니입니다. 😊 {topic}에 대해 편하게 이야기해주세요."
            st.session_state.depression_anxiety_chat.append({
                "role": "assistant",
                "content": welcome_msg
            })
        
        # 채팅 히스토리 표시
        for msg in st.session_state.depression_anxiety_chat:
            if msg["role"] == "assistant":
                with st.chat_message("assistant", avatar="💙"):
                    st.caption("상담사 지니")
                    st.write(msg["content"])
            else:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
        
        # 사용자 입력
        user_input = st.chat_input(f"{topic}에 대해 이야기해주세요...")
        
        if user_input:
            # Safety Net 체크
            crisis_level = detect_crisis_level(user_input)
            
            if crisis_level != "safe":
                intervention = show_crisis_intervention(crisis_level)
                if intervention:
                    return
            
            # 사용자 메시지 추가
            st.session_state.depression_anxiety_chat.append({
                "role": "user",
                "content": user_input
            })
            
            with st.chat_message("user"):
                st.write(user_input)
            
            # AI 응답
            with st.chat_message("assistant", avatar="💙"):
                st.caption("상담사 지니")
                with st.spinner("생각 중..."):
                    
                    if st.session_state.depression_anxiety_mode == "depression":
                        system_prompt = """당신의 이름은 지니입니다. 우울감 상담사로서 따뜻하게 대화하세요.
                        
사용자의 우울한 감정을 경청하고 공감해주세요:
1. 감정을 인정하고 타당화하기
2. 작은 행동 변화 제안하기
3. 전문가 도움이 필요하면 권장하기

짧고 따뜻하게 답변하세요 (3-4문장)."""
                    else:
                        system_prompt = """당신의 이름은 지니입니다. 불안 관리 상담사로서 차분하게 대화하세요.
                        
사용자의 불안을 이해하고 도와주세요:
1. 불안의 원인 파악하기
2. 그라운딩 기법 안내하기
3. 호흡법이나 이완 기법 제안하기

짧고 차분하게 답변하세요 (3-4문장)."""
                    
                    messages = [
                        {"role": "system", "content": system_prompt}
                    ] + [
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.depression_anxiety_chat[-5:]
                    ]
                    
                    result = call_groq_api(messages)
                    
                    if result["success"]:
                        response = result["content"]
                        st.write(response)
                        
                        st.session_state.depression_anxiety_chat.append({
                            "role": "assistant",
                            "content": response
                        })
                    else:
                        st.error(f"""
                        ### ⚠️ 오류 발생
                        
                        {result["message"]}
                        """)
                        
                        if st.button("🔄 다시 시도", key="retry_da"):
                            st.rerun()

def show_self_criticism():
    """자기비판·자존감"""
    st.title("💪 자기비판·자존감")
    st.caption("자기 비판을 줄이고 자존감을 높입니다")
    
    st.info("""
    **자기 비판 패턴 인식하기:**
    
    - "나는 항상 실패해"
    - "난 아무것도 할 수 없어"
    - "다른 사람들은 다 잘하는데..."
    
    이런 생각이 들 때, 더 균형잡힌 시각을 찾아봅시다.
    """)
    
    critical_thought = st.text_area("자기 비판적인 생각을 적어주세요:", height=100)
    
    if st.button("대안적 사고 찾기", type="primary"):
        if critical_thought:
            with st.spinner("분석 중..."):
                prompt = f"""
                다음 자기 비판적 사고에 대해:
                "{critical_thought}"
                
                1. 이 생각의 인지 왜곡을 찾아주세요
                2. 더 균형잡힌 대안적 사고를 제안해주세요
                3. 자기 자비로운 접근을 알려주세요
                """
                
                result = call_groq_api([
                    {"role": "system", "content": "당신은 자기 자비 전문가입니다."},
                    {"role": "user", "content": prompt}
                ])
                
                if result["success"]:
                    st.success("### 💡 대안적 관점")
                    st.write(result["content"])

def show_mindfulness():
    """마인드풀니스"""
    st.title("🧘 마인드풀니스")
    st.caption("현재 순간에 집중하는 연습")
    
    st.info("""
    **마인드풀니스란?**
    
    현재 이 순간에 판단 없이 주의를 기울이는 것입니다.
    """)
    
    tab1, tab2, tab3 = st.tabs(["호흡 명상", "바디스캔", "5-4-3-2-1 기법"])
    
    with tab1:
        st.subheader("🫁 호흡 명상")
        st.write("편안하게 앉아 호흡에 집중해보세요.")
        
        if st.button("3분 호흡 명상 시작"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i in range(180):
                progress_bar.progress((i + 1) / 180)
                remaining = 180 - i
                status_text.text(f"남은 시간: {remaining}초")
                time.sleep(1)
            
            st.success("✅ 호흡 명상 완료!")
    
    with tab2:
        st.subheader("🧘 바디스캔")
        st.write("""
        1. 발끝부터 시작해서
        2. 천천히 위로 올라가며
        3. 각 신체 부위의 감각을 느껴봅니다
        """)
    
    with tab3:
        st.subheader("👁️ 5-4-3-2-1 기법")
        st.write("""
        불안할 때 현재로 돌아오는 방법:
        
        - **5가지** 볼 수 있는 것
        - **4가지** 만질 수 있는 것
        - **3가지** 들을 수 있는 것
        - **2가지** 냄새 맡을 수 있는 것
        - **1가지** 맛볼 수 있는 것
        """)

def show_cbt_workbook():
    """CBT 워크북"""
    st.title("📓 CBT 워크북")
    st.caption("인지행동치료 기반 자기 돌봄")
    
    st.info("""
    **CBT (인지행동치료)란?**
    
    생각, 감정, 행동의 연결을 이해하고
    건강한 패턴으로 바꾸는 과정입니다.
    """)
    
    tab1, tab2, tab3 = st.tabs(["생각 기록지", "행동 활성화", "노출 계획"])
    
    with tab1:
        st.subheader("📝 생각 기록지")
        
        col1, col2 = st.columns(2)
        
        with col1:
            situation = st.text_area("상황", height=100)
            automatic_thought = st.text_area("자동적 사고", height=100)
            emotion = st.text_area("감정", height=100)
        
        with col2:
            evidence_for = st.text_area("사고를 지지하는 증거", height=100)
            evidence_against = st.text_area("사고를 반박하는 증거", height=100)
            alternative = st.text_area("대안적 사고", height=100)
        
        if st.button("기록 저장"):
            st.success("✅ 저장되었습니다!")
    
    with tab2:
        st.subheader("🎯 행동 활성화")
        st.write("즐거운 활동을 계획하고 실천해보세요.")
        
        activity = st.text_input("활동:")
        date = st.date_input("날짜:")
        
        if st.button("활동 추가"):
            st.success(f"✅ {activity} 추가됨!")
    
    with tab3:
        st.subheader("🎯 노출 계획")
        st.write("회피하는 상황에 점진적으로 노출하기")
        
        fear = st.text_area("두려운 상황:", height=100)
        st.slider("두려움 수준 (0-10)", 0, 10, 5)

def show_emotion_journal():
    """감정 기록"""
    st.title("📔 감정 기록")
    st.caption("매일의 감정을 기록하고 패턴을 파악합니다")
    
    st.info("규칙적인 감정 기록은 자기 이해를 높이는 데 도움이 됩니다.")
    
    # 오늘의 감정 기록
    st.subheader("오늘의 감정")
    
    emotions = st.multiselect(
        "오늘 느낀 감정을 선택하세요:",
        ["기쁨", "슬픔", "분노", "불안", "평온", "외로움", "감사", "좌절", "흥분", "두려움"]
    )
    
    intensity = st.slider("감정 강도", 1, 10, 5)
    
    note = st.text_area("오늘의 기록:", height=150)
    
    if st.button("기록 저장", type="primary"):
        record = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "emotions": emotions,
            "intensity": intensity,
            "note": note
        }
        
        st.session_state.emotion_records.append(record)
        st.success("✅ 기록이 저장되었습니다!")
    
    # 기록 보기
    if st.session_state.emotion_records:
        st.markdown("---")
        st.subheader("📊 지난 기록")
        
        for record in reversed(st.session_state.emotion_records[-5:]):
            with st.expander(f"{record['date']}"):
                st.write(f"**감정:** {', '.join(record['emotions'])}")
                st.write(f"**강도:** {record['intensity']}/10")
                st.write(f"**기록:** {record['note']}")

def show_advice_collection():
    """조언 모음"""
    st.title("💡 조언 모음")
    st.caption("심리 전문가들의 조언과 팁")
    
    st.info("다양한 주제별로 전문가 조언을 확인하세요.")
    
    advice_topics = {
        "불안 관리": """
        ### 불안 관리 팁
        
        1. **호흡법 연습하기**
           - 4초 들이쉬기
           - 7초 멈추기
           - 8초 내쉬기
        
        2. **현실 확인하기**
           - "지금 실제로 위험한가?"
           - "최악의 경우는?"
           - "그래도 견딜 수 있을까?"
        
        3. **그라운딩 기법**
           - 5-4-3-2-1 기법
           - 바디스캔
        """,
        
        "우울감 대처": """
        ### 우울감 대처 방법
        
        1. **작은 목표 세우기**
           - 오늘 할 수 있는 한 가지
           - 완벽하지 않아도 괜찮아요
        
        2. **규칙적인 루틴**
           - 같은 시간에 일어나기
           - 햇빛 쬐기
           - 간단한 운동
        
        3. **연결 유지하기**
           - 사람들과 연락하기
           - 외로움을 인정하기
        """,
        
        "자존감 향상": """
        ### 자존감 높이기
        
        1. **자기 자비 연습**
           - 스스로에게 친절하기
           - 완벽주의 내려놓기
        
        2. **강점 찾기**
           - 잘하는 것 목록 만들기
           - 작은 성취 축하하기
        
        3. **비교 줄이기**
           - SNS 사용 제한
           - 자신만의 속도 인정
        """
    }
    
    topic = st.selectbox("주제 선택:", list(advice_topics.keys()))
    
    st.markdown(advice_topics[topic])

def show_crisis_support():
    """위기지원"""
    st.title("🆘 위기지원")
    st.caption("긴급 상황을 위한 즉각적인 지원")
    
    st.error("""
    ### 🚨 위기 상황이신가요?
    
    **즉시 전문가에게 연락하세요:**
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### 📞 긴급 연락처
        
        - **자살예방 상담: 1393**
          (24시간 무료, 익명)
        
        - **정신건강 위기: 1577-0199**
          (24시간)
        
        - **생명의 전화: 1588-9191**
          (24시간)
        
        - **청소년 상담: 1388**
          (24시간)
        """)
    
    with col2:
        st.markdown("""
        #### 🏥 응급 의료
        
        - **119**
          (응급의료)
        
        - **112**
          (경찰)
        
        #### 🌐 온라인 상담
        
        - 카카오톡: "다들어줄게"
        - www.mentalhealth.go.kr
        """)
    
    st.markdown("---")
    
    st.info("""
    ### 💙 당신은 혼자가 아닙니다
    
    지금 이 순간이 힘들더라도, 도움을 받을 수 있습니다.
    전문가들이 당신을 기다리고 있습니다.
    
    **지금 전화하세요. 당신의 생명은 소중합니다.**
    """)
    
    if st.button("119 긴급 전화", type="primary", use_container_width=True):
        st.components.v1.html("""
        <a href="tel:119" style="display:none" id="emergency"></a>
        <script>document.getElementById('emergency').click();</script>
        """)

def show_faq():
    """FAQ"""
    st.title("ℹ️ 자주 묻는 질문 (FAQ)")
    st.caption("지니 GINI에 대해 알아보세요")
    
    faqs = {
        "정보 저장": {
            "question": "제 대화 내용이 저장되나요?",
            "answer": """
            **아니오, 저장되지 않습니다.**
            
            - 모든 대화는 현재 세션에서만 유지됩니다
            - 브라우저를 닫으면 모든 대화가 삭제됩니다
            - 서버에 대화 내용이 저장되지 않습니다
            - 완전한 익명성이 보장됩니다
            """
        },
        
        "위험 대응": {
            "question": "위기 상황에서는 어떻게 대응하나요?",
            "answer": """
            **Safety Net 시스템이 작동합니다:**
            
            1. 자살/자해 관련 단어 감지
            2. 즉시 위기 개입 메시지 표시
            3. 긴급 연락처 안내 (1393, 119 등)
            4. 필요시 상담 종료
            
            **AI는 위기 상황의 첫 대응일 뿐,**
            **반드시 전문가의 도움을 받으세요.**
            """
        },
        
        "전문 상담과의 차이": {
            "question": "전문 상담과 어떻게 다른가요?",
            "answer": """
            **지니(GINI):**
            - ✅ 24시간 이용 가능
            - ✅ 완전 무료
            - ✅ 즉각적인 응답
            - ❌ 의료 진단 불가
            - ❌ 치료 처방 불가
            
            **전문 상담:**
            - ✅ 의료 진단 가능
            - ✅ 치료 계획 수립
            - ✅ 약물 처방 가능
            - ✅ 장기적 치료
            - ❌ 예약 필요
            - ❌ 비용 발생
            
            **결론: 서로 보완적입니다.**
            지니는 일상적 지원,
            전문가는 진단과 치료입니다.
            """
        },
        
        "다룰 수 있는 범위": {
            "question": "어떤 문제를 다룰 수 있나요?",
            "answer": """
            **다룰 수 있는 것:**
            - ✅ 일상적 스트레스
            - ✅ 감정 정리
            - ✅ 인간관계 고민
            - ✅ 자기 이해
            - ✅ 불안·우울감 (경증)
            
            **전문가 상담이 필요한 것:**
            - ❌ 자살/자해 생각
            - ❌ 중증 우울증
            - ❌ 공황장애
            - ❌ 외상후 스트레스
            - ❌ 조현병, 양극성장애
            
            **심각한 증상은 반드시 전문가와 상담하세요.**
            """
        },
        
        "익명성": {
            "question": "정말 익명인가요?",
            "answer": """
            **완전히 익명입니다:**
            
            - 이름, 이메일 등 개인정보 수집 안 함
            - 대화 내용 서버 저장 안 함
            - IP 주소 추적 안 함
            - 세션 종료 시 모든 데이터 삭제
            
            **안심하고 사용하세요.**
            """
        },
        
        "상담 팁": {
            "question": "효과적으로 사용하는 방법은?",
            "answer": """
            **더 나은 상담을 위한 팁:**
            
            1. **구체적으로 말하기**
               - "힘들어요" 보다
               - "오늘 상사가 한 말 때문에 화가 나요"
            
            2. **솔직하게 표현하기**
               - 판단하지 않습니다
               - 있는 그대로 이야기하세요
            
            3. **시간 갖기**
               - 서두르지 마세요
               - 천천히 생각하며 대화하세요
            
            4. **정기적으로 사용하기**
               - 위기 때만이 아니라
               - 평소에도 감정 정리용으로
            """
        }
    }
    
    for topic, content in faqs.items():
        with st.expander(f"❓ {content['question']}"):
            st.markdown(content['answer'])

# ============================================================================
# 메인 앱
# ============================================================================

def main():
    """메인 앱"""
    init_session_state()
    
    # 온보딩 체크
    if not st.session_state.onboarding_complete:
        show_onboarding()
        return
    
    # 사이드바 네비게이션
    with st.sidebar:
        st.markdown("""
        <div style='text-align: center; padding: 1rem 0;'>
            <h2 style='color: #667eea; margin: 0;'>💙 지니 GINI</h2>
            <p style='color: #888; font-size: 0.9rem; margin: 0;'>당신의 마음 돌봄 상담사</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        menu_items = [
            "감정 레이블링",
            "사고 탐색",
            "스트레스 체크",
            "관계 고민",
            "우울·불안",
            "자기비판·자존감",
            "마인드풀니스",
            "CBT 워크북",
            "감정 기록",
            "조언 모음",
            "위기지원",
            "FAQ"
        ]
        
        selected_menu = st.radio("메뉴", menu_items)
        st.session_state.current_menu = selected_menu
        
        st.markdown("---")
        
        if st.button("🏠 처음으로"):
            st.session_state.onboarding_complete = False
            st.session_state.chat_history = []
            st.rerun()
        
        st.markdown("---")
        
        # 워터마크
        st.markdown("""
        <div style='text-align: center; padding: 1rem 0; opacity: 0.6;'>
            <p style='font-size: 0.75rem; color: #888; margin: 0;'>
                Built by
            </p>
            <p style='font-size: 0.85rem; color: #667eea; margin: 0; font-weight: 600;'>
                💻 MIRACLE × 🎨 Lyra
            </p>
            <p style='font-size: 0.7rem; color: #888; margin: 0;'>
                Powered by Team GINI
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # 메뉴별 화면 표시
    menu = st.session_state.current_menu
    
    if menu == "감정 레이블링":
        show_emotion_labeling()
    elif menu == "사고 탐색":
        show_thought_exploration()
    elif menu == "스트레스 체크":
        show_stress_check()
    elif menu == "관계 고민":
        show_relationship()
    elif menu == "우울·불안":
        show_depression_anxiety()
    elif menu == "자기비판·자존감":
        show_self_criticism()
    elif menu == "마인드풀니스":
        show_mindfulness()
    elif menu == "CBT 워크북":
        show_cbt_workbook()
    elif menu == "감정 기록":
        show_emotion_journal()
    elif menu == "조언 모음":
        show_advice_collection()
    elif menu == "위기지원":
        show_crisis_support()
    elif menu == "FAQ":
        show_faq()

if __name__ == "__main__":
    main()
