import streamlit as st

# 1. 페이지 기본 설정 (타이틀 및 레이아웃)
st.set_page_config(
    page_title="구서초등학교 AI 맞춤법 튜터",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. 세션 상태 초기화 (로그인 및 유저 정보 공유용)
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'user_role' not in st.session_state:
    st.session_state['user_role'] = None
if 'user_name' not in st.session_state:
    st.session_state['user_name'] = ""

# 3. 메인 대문 UI 디자인
st.markdown(
    "<h3 style='text-align: center; color: #4A90E2; font-family: -apple-system; font-weight: bold;'>✨ 우리 반 우리말 나침반 ✨</h3>",
    unsafe_allow_html=True)
st.markdown("<h1 style='text-align: center; margin-bottom: 10px; font-size: 3rem;'>📝 구서초 AI 말글샘</h1>",
            unsafe_allow_html=True)
st.markdown(
    "<p style='text-align: center; color: #666666; margin-bottom: 40px;'>스마트폰과 신조어에 익숙한 우리들을 위한 올바른 문해력 키우기 프로젝트</p>",
    unsafe_allow_html=True)

# 4. 프로그램 소개 (기획 아이디어 녹여내기)
with st.container():
    st.info(
        "📱 **혹시 줄임말이나 신조어 때문에 진짜 맞춤법이 헷갈린 적이 있었나요?**\n\n"
        "**'AI 말글샘'**은 여러분이 일상에서 자주 틀리는 맞춤법을 찾아내어 어디가 왜 틀렸는지 눈눈높이에 맞춰 "
        "다정하게 알려주는 똑똑한 인공지능 선생님입니다. AI 짝꿍과 함께 대화하고 퀴즈를 풀며 올바른 언어 습관을 길러보세요!"
    )

st.markdown("<br>", unsafe_allow_html=True)

# 5. 대시보드 형태의 퀵 네비게이션 (바로가기 메뉴)
st.subheader("🚀 원하는 기능으로 바로가기")

# 4개의 열을 만들어 카드 형태로 배치
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        """
        <div style='background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 5px solid #4A90E2; min-height: 150px;'>
            <h4 style='margin-top:0;'>🔐 로그인</h4>
            <p style='font-size: 0.9rem; color: #555;'>나의 학습 기록과 오답 노트를 불러오기 위해 접속합니다.</p>
        </div>
        """, unsafe_allow_html=True
    )
    if st.button("로그인 하러 가기", key="btn_login", use_container_width=True):
        st.switch_page("pages/01_로그인.py")

with col2:
    st.markdown(
        """
        <div style='background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 5px solid #2ECC71; min-height: 150px;'>
            <h4 style='margin-top:0;'>✍️ 회원가입</h4>
            <p style='font-size: 0.9rem; color: #555;'>처음 방문했나요? 학생 또는 선생님 계정을 생성합니다.</p>
        </div>
        """, unsafe_allow_html=True
    )
    if st.button("회원가입 하러 가기", key="btn_join", use_container_width=True):
        st.switch_page("pages/02_회원가입.py")

with col3:
    st.markdown(
        """
        <div style='background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 5px solid #E67E22; min-height: 150px;'>
            <h4 style='margin-top:0;'>🤖 맞춤법 챗봇</h4>
            <p style='font-size: 0.9rem; color: #555;'>헷갈리는 단어나 문장을 써서 AI 선생님에게 실시간으로 질문하세요.</p>
        </div>
        """, unsafe_allow_html=True
    )
    if st.button("AI 챗봇 시작하기", key="btn_chatbot", use_container_width=True):
        st.switch_page("pages/03_🤖_맞춤법_챗봇.py")

with col4:
    st.markdown(
        """
        <div style='background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 5px solid #9B59B6; min-height: 150px;'>
            <h4 style='margin-top:0;'>🎯 맞춤법 퀴즈</h4>
            <p style='font-size: 0.9rem; color: #555;'>우리 반 친구들이 자주 틀리는 단어로 만든 맞춤형 퀴즈에 도전하세요.</p>
        </div>
        """, unsafe_allow_html=True
    )
    if st.button("퀴즈 도전하기", key="btn_quiz", use_container_width=True):
        st.switch_page("pages/04_🎯_맞춤법_퀴즈.py")

st.markdown("---")

# 6. 하단 특징 안내 (학습 가이드 분위기 조성)
st.subheader("💡 우리 반 맞춤법 교실은 어떻게 운영되나요?")

feat_col1, feat_col2 = st.columns(2)

with feat_col1:
    st.markdown("#### 💬 친절하고 다정한 실시간 피드백")
    st.write("단순히 맞았다 틀렸다만 알려주는 것이 아니라, 초등학생 눈높이에 맞게 원리와 예시를 들어 다정하게 설명해 줍니다.")

    st.markdown("#### 📖 자동으로 쌓이는 나만의 오답노트")
    st.write("챗봇과 대화하며 확인한 단어나 퀴즈에서 틀린 문제들은 나만의 오답노트에 기록되어 언제든 복습할 수 있습니다.")

with feat_col2:
    st.markdown("#### 📊 우리 반 맞춤법 약점 파악 (교사용)")
    st.write("선생님은 대시보드를 통해 학생들이 어떤 문법 요소를 어려워하는지 워드클라우드 데이터로 한눈에 확인하고 개별 맞춤 지도를 할 수 있습니다.")

    st.markdown("#### 🎮 지루하지 않은 게임형 퀴즈")
    st.write("점수를 바탕으로 스스로의 문법 인지 수준을 확인하고, 실력이 성장하는 성취감을 느낄 수 있도록 돕습니다.")