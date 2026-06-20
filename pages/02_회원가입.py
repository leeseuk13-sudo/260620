import streamlit as st
from supabase import create_client, Client
import time

# 1. 페이지 설정 (중앙 정렬 레이아웃)
st.set_page_config(page_title="회원가입 - AI 말글샘", page_icon="✍️", layout="centered")


# 2. Supabase DB 연결 함수
@st.cache_resource
def init_connection():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)


supabase = init_connection()

# 3. 화면 UI 디자인
st.markdown("<h2 style='text-align: center; color: #2ECC71;'>✍️ AI 말글샘 회원가입</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #666;'>구서초 5학년 친구들, 환영해요! 나만의 오답노트를 만들기 위해 가입해 주세요.</p>",
            unsafe_allow_html=True)
st.markdown("---")

# 4. 회원가입 입력 폼
with st.form("signup_form"):
    st.subheader("계정 정보 입력")
    new_username = st.text_input("아이디 (영어와 숫자로 만들어주세요)")
    new_password = st.text_input("비밀번호", type="password")
    password_confirm = st.text_input("비밀번호 확인", type="password")

    role = st.selectbox("가입 유형", ["학생(Student)", "선생님(Teacher)"])
    role_value = "student" if "학생" in role else "teacher"

    # 가입하기 버튼
    submit_button = st.form_submit_button("가입하기", use_container_width=True)

    if submit_button:
        # 입력값 검사
        if not new_username or not new_password:
            st.error("아이디와 비밀번호를 모두 입력해 주세요!")
        elif new_password != password_confirm:
            st.error("비밀번호가 서로 다릅니다. 다시 확인해 주세요!")
        else:
            # DB에서 중복 아이디 확인
            response = supabase.table("users").select("*").eq("username", new_username).execute()
            if len(response.data) > 0:
                st.error("이미 사용 중인 아이디입니다. 다른 아이디를 입력해 주세요.")
            else:
                # DB에 새 사용자 추가
                insert_data = {
                    "username": new_username,
                    "password": new_password,
                    "role": role_value
                }
                supabase.table("users").insert(insert_data).execute()

                st.success("🎉 회원가입이 완료되었습니다! 로그인 페이지로 이동합니다.")
                time.sleep(1.5)  # 1.5초 대기 후 페이지 이동
                st.switch_page("pages/01_로그인.py")