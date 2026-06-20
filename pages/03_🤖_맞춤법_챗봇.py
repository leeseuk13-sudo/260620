import streamlit as st
from supabase import create_client
from google import genai
from google.genai import types

# ── 1. 페이지 설정 ───────────────────────────────────────────────
st.set_page_config(
    page_title="AI 맞춤법 챗봇",
    page_icon="🤖",
    layout="centered"
)

# ── 2. DB 연결 ───────────────────────────────────────────────────
@st.cache_resource
def init_connection():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)

supabase = init_connection()

# ── 3. Gemini 설정 (최신 SDK 방식으로 변경) ─────────────────────────
client = genai.Client(api_key=st.secrets["gemini"]["api_key"])

# ── 4. CSS 스타일 ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Jua&family=Nanum+Gothic:wght@400;700&display=swap');

[data-testid="stAppViewContainer"] {
    background: linear-gradient(160deg, #e8f4fd 0%, #fef9ec 100%);
    font-family: 'Nanum Gothic', sans-serif;
}
.chat-header {
    text-align: center;
    padding: 1.5rem 0 0.5rem;
}
.chat-header h1 {
    font-family: 'Jua', sans-serif;
    font-size: 2rem;
    color: #1a1a2e;
    margin-bottom: 0.3rem;
}
.chat-header p { color: #666; font-size: 0.95rem; }
.mascot {
    font-size: 3rem;
    display: block;
    text-align: center;
    animation: bounce 2s infinite;
}
@keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50%       { transform: translateY(-8px); }
}
.tip-card {
    background: white;
    border-radius: 16px;
    padding: 1rem 1.4rem;
    margin: 0.8rem 0;
    border-left: 5px solid #4a90d9;
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    font-size: 0.9rem;
    color: #444;
    line-height: 1.7;
}
.bubble-user {
    background: #4a90d9;
    color: white;
    border-radius: 18px 18px 4px 18px;
    padding: 0.8rem 1.1rem;
    margin: 0.4rem 0;
    max-width: 80%;
    margin-left: auto;
    font-size: 0.95rem;
    line-height: 1.6;
    word-break: keep-all;
}
.bubble-ai {
    background: white;
    color: #1a1a2e;
    border-radius: 18px 18px 18px 4px;
    padding: 0.8rem 1.1rem;
    margin: 0.4rem 0;
    max-width: 85%;
    font-size: 0.95rem;
    line-height: 1.7;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    word-break: keep-all;
    border-left: 3px solid #4a90d9;
}
.label-user {
    text-align: right;
    font-size: 0.75rem;
    color: #888;
    margin-bottom: 2px;
}
.label-ai {
    font-size: 0.75rem;
    color: #888;
    margin-bottom: 2px;
}
.login-box {
    background: #fff3cd;
    border-radius: 12px;
    padding: 1.2rem;
    text-align: center;
    border: 1px solid #ffc107;
    margin: 1rem 0;
}
div[data-testid="stButton"] > button {
    border-radius: 10px;
    font-family: 'Nanum Gothic', sans-serif;
}
</style>
""", unsafe_allow_html=True)

# ── 5. 로그인 확인 ───────────────────────────────────────────────
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# ── 6. 헤더 ─────────────────────────────────────────────────────
st.markdown("""
<div class="chat-header">
    <span class="mascot">🤖</span>
    <h1>AI 맞춤법 챗봇</h1>
    <p>헷갈리는 맞춤법, 뭐든지 물어봐! 친절하게 알려줄게 😊</p>
</div>
""", unsafe_allow_html=True)

# ── 7. 예시 안내 카드 ────────────────────────────────────────────
with st.expander("💡 이렇게 물어봐 보세요!", expanded=False):
    st.markdown("""
    <div class="tip-card">
    ✏️ <b>맞춤법 검사</b>: "어제 밥을 먹었는대 맛있었어" → 틀린 곳을 찾아줘!<br>
    🔍 <b>헷갈리는 단어</b>: '되' 와 '돼' 중에 뭐가 맞아?<br>
    📖 <b>이유 설명</b>: '왠지'는 왜 '웬지'가 아니야?<br>
    ✍️ <b>문장 교정</b>: "나는 학교에 갔다왔어" 이 문장 맞아?
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ── 8. 채팅 히스토리 초기화 ─────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

# ── 9. AI 시스템 프롬프트 ────────────────────────────────────────
SYSTEM_PROMPT = """
너는 초등학교 5학년 학생들을 위한 '맞춤법 AI 선생님'이야.
학교 이름은 구서초등학교야.

[말투 규칙]
- 항상 친근하고 다정하게 말해줘. 반말로 대화해도 괜찮아 (예: "~야", "~이야", "~해봐")
- 틀린 맞춤법을 지적할 때는 절대 혼내지 말고, 칭찬하면서 부드럽게 알려줘
- 어려운 문법 용어 대신 쉬운 말로 설명해줘
- 이모지를 자연스럽게 활용해서 친근한 느낌을 줘
- 설명은 짧고 명확하게, 예시를 꼭 포함해줘

[답변 형식]
맞춤법 오류가 있는 문장을 받으면 반드시 이 순서로 답해줘:

1. ✅ 고친 문장: (올바른 문장 전체)
2. 🔍 틀린 부분 설명: 어디가 왜 틀렸는지 쉽게 설명
3. 💡 기억 팁: 앞으로 헷갈리지 않도록 도움이 되는 짧은 팁
4. 👏 응원 한마디: 학생을 격려하는 짧은 말

단어나 맞춤법 규칙을 물어보면:
1. 📖 정확한 답: 어떤 것이 맞는지
2. 🔍 이유 설명: 왜 그런지 쉽게
3. 📝 예시 문장: 올바른 사용 예시 2개

[중요]
- 맞춤법, 한글 문법, 띄어쓰기와 관련 없는 질문이 오면 "나는 맞춤법 전문이야! 맞춤법에 대해 물어봐줘 😊" 라고만 답해줘
- 학생이 문장을 보내면 틀린 부분이 있는지 꼭 확인해줘
- 문장이 완벽히 맞으면 칭찬을 듬뿍 해줘
"""

# ── 10. Gemini AI 응답 함수 (최신 패키지 적용) ──────────────────────
def get_ai_response(user_message: str, history: list) -> str:
    context = ""
    for turn in history[-5:-1]:
        speaker = "학생" if turn["role"] == "user" else "AI 선생님"
        context += f"{speaker}: {turn['content']}\n"

    final_prompt = f"[이전 대화 기록]\n{context}\n\n[현재 학생의 질문]\n학생: {user_message}"

    # 구글 최신 패키지 규격에 맞춘 호출 방식
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=final_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
        )
    )
    return response.text

# ── 11. 채팅 로그 저장 (Supabase) ───────────────────────────────
def save_chat_log(username: str, user_msg: str, ai_msg: str):
    try:
        supabase.table("chat_logs").insert({
            "username": username,
            "wrong_text": user_msg,
            "corrected_text": ai_msg
        }).execute()
    except Exception:
        pass

# ── 12. 이전 대화 출력 ──────────────────────────────────────────
for msg in st.session_state["chat_history"]:
    if msg["role"] == "user":
        st.markdown(f'<div class="label-user">나 👤</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="bubble-user">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="label-ai">🤖 AI 맞춤법 선생님</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="bubble-ai">{msg["content"]}</div>', unsafe_allow_html=True)

# ── 13. 로그인 안내 ─────────────────────────────────────────────
if not st.session_state.get("logged_in"):
    st.markdown("""
    <div class="login-box">
        ⚠️ <b>로그인 후 대화 내용이 저장돼요!</b><br>
        로그인하지 않아도 챗봇은 사용할 수 있어요 😊
    </div>
    """, unsafe_allow_html=True)

# ── 14. 빠른 질문 버튼 ──────────────────────────────────────────
st.markdown("**⚡ 빠른 질문**")
qcol1, qcol2, qcol3 = st.columns(3)
quick_question = None
with qcol1:
    if st.button("'되' vs '돼' 차이가 뭐야?", use_container_width=True):
        quick_question = "'되' 와 '돼' 중에 어떤 걸 써야 해? 차이점을 알려줘!"
with qcol2:
    if st.button("'왠지' vs '웬지' 뭐가 맞아?", use_container_width=True):
        quick_question = "'왠지'와 '웬지' 중에 어떤 게 맞아?"
with qcol3:
    if st.button("띄어쓰기 헷갈려요 😅", use_container_width=True):
        quick_question = "띄어쓰기가 자주 헷갈려. 기본 규칙을 쉽게 알려줘!"

# ── 15. 사용자 입력 ─────────────────────────────────────────────
user_input = st.chat_input("맞춤법이 궁금한 문장이나 단어를 입력해봐! ✏️")
if quick_question:
    user_input = quick_question

# ── 16. AI 응답 처리 ─────────────────────────────────────────────
if user_input:
    st.session_state["chat_history"].append({"role": "user", "content": user_input})
    st.markdown(f'<div class="label-user">나 👤</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="bubble-user">{user_input}</div>', unsafe_allow_html=True)

    with st.spinner("🤖 AI 선생님이 생각하는 중..."):
        try:
            ai_response = get_ai_response(user_input, st.session_state["chat_history"])
        except Exception as e:
            ai_response = f"🚨 에러 원인 발견: {str(e)}"

    st.session_state["chat_history"].append({"role": "assistant", "content": ai_response})
    st.markdown(f'<div class="label-ai">🤖 AI 맞춤법 선생님</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="bubble-ai">{ai_response}</div>', unsafe_allow_html=True)

    # 데이터베이스 저장 기능 복구
    if st.session_state.get("logged_in"):
        save_chat_log(
            st.session_state.get("user_name", "unknown"),
            user_input,
            ai_response
        )
    st.rerun()

# ── 17. 하단 버튼 ────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
bcol1, bcol2, bcol3 = st.columns(3)
with bcol1:
    if st.button("🗑️ 대화 초기화", use_container_width=True):
        st.session_state["chat_history"] = []
        st.rerun()
with bcol2:
    if st.button("🏠 홈으로", use_container_width=True):
        st.switch_page("app.py")
with bcol3:
    if st.button("🎯 퀴즈 풀러 가기", use_container_width=True):
        st.switch_page("pages/04_맞춤법_퀴즈.py")