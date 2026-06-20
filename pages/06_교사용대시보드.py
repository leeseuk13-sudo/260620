import streamlit as st
import pandas as pd
from supabase import create_client
import plotly.express as px

# ── 1. 페이지 설정 ───────────────────────────────────────────────
st.set_page_config(page_title="교사용 대시보드", page_icon="📊", layout="wide")

# ── 2. 권한 확인 (선생님만 접근 가능) ──────────────────────────────
if 'logged_in' not in st.session_state or not st.session_state['logged_in']:
    st.warning("🔒 로그인이 필요한 서비스입니다.")
    st.stop()

if st.session_state.get('user_role') != 'teacher':
    st.error("🚨 선생님 계정으로만 접근할 수 있는 통계 페이지입니다. 학생은 이용할 수 없어요!")
    st.stop()


# ── 3. DB 연결 ───────────────────────────────────────────────────
@st.cache_resource
def init_connection():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)


supabase = init_connection()

# ── 4. 화면 헤더 ────────────────────────────────────────────────
st.markdown("<h1 style='color: #2c3e50;'>📊 구서초 5학년 맞춤법 학습 현황</h1>", unsafe_allow_html=True)
st.markdown("우리 반 아이들의 AI 챗봇 활용 데이터와 오답 현황을 한눈에 확인하세요.")
st.markdown("---")

# ── 5. 데이터 불러오기 및 시각화 ──────────────────────────────────
with st.spinner("데이터베이스에서 학습 기록을 분석 중입니다..."):
    try:
        # DB에서 데이터 가져오기
        chat_res = supabase.table("chat_logs").select("*").execute()
        users_res = supabase.table("users").select("*").eq("role", "student").execute()

        chat_data = chat_res.data
        student_data = users_res.data

        if not chat_data:
            st.info("아직 누적된 학생 대화 데이터가 없습니다.")
        else:
            df_chat = pd.DataFrame(chat_data)

            # 상단 핵심 지표 (Metrics)
            col1, col2, col3 = st.columns(3)
            col1.metric(label="가입한 학생 수", value=f"{len(student_data)} 명")
            col2.metric(label="누적 질문 횟수", value=f"{len(df_chat)} 건")
            col3.metric(label="평균 질문 횟수", value=f"{round(len(df_chat) / max(len(student_data), 1), 1)} 건")

            st.markdown("<br>", unsafe_allow_html=True)

            # 중간 차트 영역
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                st.subheader("🏆 학생별 질문 참여도")
                # 학생별 질문 횟수 집계
                user_counts = df_chat['username'].value_counts().reset_index()
                user_counts.columns = ['학생 아이디', '질문 횟수']

                # Plotly 바 차트 생성
                fig_bar = px.bar(user_counts, x='학생 아이디', y='질문 횟수',
                                 color='질문 횟수', color_continuous_scale='Blues')
                st.plotly_chart(fig_bar, use_container_width=True)

            with chart_col2:
                st.subheader("📝 최근 헷갈린 문장들 (실시간)")
                # 최근 질문 10개만 추려서 보여주기
                recent_df = df_chat[['created_at', 'username', 'wrong_text']].copy()
                recent_df['created_at'] = pd.to_datetime(recent_df['created_at']).dt.strftime('%m/%d %H:%M')
                recent_df = recent_df.sort_values(by='created_at', ascending=False).head(10)
                recent_df.columns = ['시간', '학생', '입력한 문장']
                st.dataframe(recent_df, hide_index=True, use_container_width=True)

    except Exception as e:
        st.error(f"데이터를 분석하는 중 오류가 발생했습니다: {e}")