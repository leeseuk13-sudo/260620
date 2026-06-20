import streamlit as st
from supabase import create_client, Client
import time

# 1. 페이지 설정
st.set_page_config(page_title="로그인 - AI 말글샘", page_icon="🔐", layout="centered")


# 2. Supabase DB 연결 함수
@st.cache_resource
def init_connection():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)


supabase = init_connection()

# 3. 화면 UI 디자인
st.markdown("<h2 style='text-align: center; color: #4A90E2;'>🔐 AI 말글샘 로그인</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #666;'>나만의 맞춤법 짝꿍을 만나러 가볼까요?</p>", unsafe_allow_html=True)
st.markdown("---")

# 세션 상태 초기화 보호
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# 이미 로그인한 상태일 때의 화면
if st.session_state['logged_in']:
    st.info(f"✨ 이미 로그인되어 있습니다. (아이디: {st.session_state['user_name']})")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("홈으로 가기", use_container_width=True):
            st.switch_page("app.py")
    with col2:
        if st.button("로그아웃", use_container_width=True):
            st.session_state['logged_in'] = False
            st.session_state['user_name'] = ""
            st.session_state['user_role'] = None
            st.rerun()

# 로그인 전 화면
else:
    with st.form("login_form"):
        username = st.text_input("아이디")
        password = st.text_input("비밀번호", type="password")

        submit_button = st.form_submit_button("로그인", use_container_width=True)

        if submit_button:
            if not username or not password:
                st.warning("아이디와 비밀번호를 입력해 주세요.")
            else:
                # DB에서 아이디와 비밀번호 일치하는지 확인
                response = supabase.table("users").select("*").eq("username", username).eq("password",
                                                                                           password).execute()

                if len(response.data) > 0:  # 일치하는 정보가 있다면
                    user_info = response.data[0]
                    # 세션에 로그인 정보 저장
                    st.session_state['logged_in'] = True
                    st.session_state['user_name'] = user_info['username']
                    st.session_state['user_role'] = user_info['role']

                    st.success(f"환영합니다, {username}님! AI 챗봇으로 이동합니다.")
                    time.sleep(1)  # 1초 대기 후 챗봇 페이지로 자동 이동
                    st.switch_page("pages/03_🤖_맞춤법_챗봇.py")
                else:
                    st.error("아이디 또는 비밀번호가 틀렸습니다. 다시 확인해 주세요.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.write("아직 계정이 없나요?")
    if st.button("회원가입 하러 가기", use_container_width=True):
        st.switch_page("pages/02_회원가입.py")