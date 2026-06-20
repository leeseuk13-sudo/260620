import streamlit as st
import pandas as pd
from supabase import create_client

# ── 1. 페이지 설정 ───────────────────────────────────────────────
st.set_page_config(page_title="나만의 오답노트", page_icon="📖", layout="centered")

# ── 2. 로그인 확인 ───────────────────────────────────────────────
if 'logged_in' not in st.session_state or not st.session_state['logged_in']:
    st.warning("🔒 로그인이 필요한 서비스입니다. 왼쪽 메뉴에서 로그인을 먼저 해주세요!")
    st.stop()


# ── 3. DB 연결 ───────────────────────────────────────────────────
@st.cache_resource
def init_connection():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)


supabase = init_connection()

# ── 4. CSS 스타일 ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Jua&family=Nanum+Gothic:wght@400;700&display=swap');

[data-testid="stAppViewContainer"] {
    background: linear-gradient(160deg, #fdfbfb 0%, #ebedee 100%);
    font-family: 'Nanum Gothic', sans-serif;
}
.note-header {
    text-align: center;
    padding: 1.5rem 0 1rem;
}
.note-header h1 {
    font-family: 'Jua', sans-serif;
    color: #2c3e50;
}
.stat-box {
    background-color: white;
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
    box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    border-top: 4px solid #f39c12;
    margin-bottom: 2rem;
}
</style>
""", unsafe_allow_html=True)

# ── 5. 헤더 및 소개 ─────────────────────────────────────────────
username = st.session_state['user_name']

st.markdown(f"""
<div class="note-header">
    <span style="font-size: 3rem;">📖</span>
    <h1>{username}의 맞춤법 오답노트</h1>
    <p style="color: #7f8c8d;">AI 선생님과 대화하며 배운 내용을 복습해 보세요!</p>
</div>
""", unsafe_allow_html=True)

# ── 6. 데이터 불러오기 및 화면 출력 ────────────────────────────────
with st.spinner("데이터를 불러오는 중입니다..."):
    try:
        response = supabase.table("chat_logs").select("created_at, wrong_text, corrected_text").eq("username",
                                                                                                   username).order(
            "created_at", desc=True).execute()
        data = response.data

        if len(data) == 0:
            st.info("💡 아직 기록이 없어요! AI 챗봇과 먼저 대화를 나누어 보세요.")
        else:
            st.markdown(f"""
            <div class="stat-box">
                <h3 style="margin:0; color:#f39c12;">총 {len(data)}개의 맞춤법을 배웠어요! 🎉</h3>
            </div>
            """, unsafe_allow_html=True)

            df = pd.DataFrame(data)
            df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y년 %m월 %d일')


            # --- 💡 핵심 추가: 텍스트 요약(추출) 함수 ---
            def extract_core_explanation(text):
                """AI 답변에서 '[🔍 틀린 부분 설명]' 부분만 쏙 뽑아내는 함수"""
                try:
                    if "[🔍 틀린 부분 설명]" in text and "[💡 기억 팁]" in text:
                        start = text.find("[🔍 틀린 부분 설명]") + len("[🔍 틀린 부분 설명]")
                        end = text.find("[💡 기억 팁]")
                        return text[start:end].strip()  # 앞뒤 공백 제거하고 핵심만 반환
                    else:
                        # 혹시 형식이 어긋났을 경우 40글자만 보여주기
                        return text[:40] + "..." if len(text) > 40 else text
                except:
                    return text


            def shorten_user_text(text):
                """학생이 쓴 문장이 길면 20글자로 자르기"""
                return text[:20] + "..." if len(text) > 20 else text


            # 데이터프레임(표)에 요약 함수 적용
            df['wrong_text'] = df['wrong_text'].apply(shorten_user_text)
            df['corrected_text'] = df['corrected_text'].apply(extract_core_explanation)
            # ---------------------------------------------

            df.rename(columns={
                'created_at': '공부한 날짜',
                'wrong_text': '내가 입력한 문장',
                'corrected_text': 'AI 선생님의 핵심 설명'
            }, inplace=True)

            st.dataframe(df, hide_index=True, use_container_width=True)

    except Exception as e:
        st.error(f"데이터를 불러오는 중 문제가 발생했습니다: {e}")

# ── 7. 하단 네비게이션 ──────────────────────────────────────────
st.markdown("<br><br>", unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    if st.button("🤖 챗봇에게 다시 질문하기", use_container_width=True):
        st.switch_page("pages/03_🤖_맞춤법_챗봇.py")
with col2:
    if st.button("🏠 홈으로 가기", use_container_width=True):
        st.switch_page("app.py")