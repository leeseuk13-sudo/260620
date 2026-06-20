import streamlit as st
import random
import time

# ── 1. 페이지 설정 ───────────────────────────────────────────────
st.set_page_config(page_title="맞춤법 서바이벌", page_icon="🐣", layout="centered")

# ── 2. 문제 은행 (5학년 단골 헷갈림 맞춤법 30선) ───────────────────
QUESTION_BANK = [
    {"q": "오랜만에 만난 친구를 보고 ___ 반가웠다.", "opts": ["정말", "정말"], "ans_idx": -1},
    # Placeholder, will use actual structure below
    {"q": "친구를 ___ 만났다.", "opts": ["오랜만에", "오랫만에"], "ans": "오랜만에", "exp": "'오래간만'의 줄임말이므로 '오랜만'이 맞아요!"},
    {"q": "정말 ___ 일이 생겼어.", "opts": ["어이없는", "어의없는"], "ans": "어이없는", "exp": "'어이'가 맞아요. '어의'는 옛날 왕의 병을 고치던 의사랍니다!"},
    {"q": "오늘이 ___이지?", "opts": ["며칠", "몇일"], "ans": "며칠", "exp": "'몇일'이라는 단어는 우리말에 없어요. 항상 '며칠'만 씁니다!"},
    {"q": "교실에서 뛰면 절대 ___.", "opts": ["안 되", "안 돼"], "ans": "안 돼",
     "exp": "'돼'는 '되어'의 줄임말이에요. '안 되어'가 자연스러우니 '안 돼'가 맞습니다."},
    {"q": "오늘은 ___ 기분이 좋은 날이다.", "opts": ["왠지", "웬지"], "ans": "왠지", "exp": "'왜 그런지 모르게'라는 뜻일 때는 '왠지'를 씁니다."},
    {"q": "네가 산 그 가방, ___ 샀어?", "opts": ["왠", "웬"], "ans": "웬",
     "exp": "명사 앞을 꾸며줄 때는 '어찌 된'이라는 뜻의 '웬'을 씁니다. (예: 웬 떡이냐!)"},
    {"q": "아이스크림이 ___ 다 녹아버렸다.", "opts": ["금새", "금세"], "ans": "금세", "exp": "'금시(今時)에'가 줄어든 말이므로 '금세'가 맞습니다."},
    {"q": "모둠 활동에서 각자의 ___을 다하자.", "opts": ["역할", "역활"], "ans": "역할", "exp": "'역할(役割)'이 올바른 한자어 표기입니다."},
    {"q": "밥을 다 먹었으니 ___를 할 차례다.", "opts": ["설거지", "설겆이"], "ans": "설거지",
     "exp": "'설겆다'라는 말이 사라졌기 때문에 소리 나는 대로 '설거지'로 적어요."},
    {"q": "감기가 빨리 ___ 좋겠어.", "opts": ["낫으면", "나았으면"], "ans": "나았으면",
     "exp": "'낫다'는 모음 앞에서 'ㅅ'이 사라져서 '나아', '나으니', '나았으면'이 됩니다."},
    {"q": "이 옷은 누구에게나 ___ 어울린다.", "opts": ["무난하게", "문안하게"], "ans": "무난하게", "exp": "'까다롭지 않다'는 뜻은 '무난(無難)하다'입니다."},
    {"q": "숙제를 다 못 했는데 ___!", "opts": ["어떻해", "어떡해"], "ans": "어떡해", "exp": "'어떻게 해'가 줄어든 말이므로 '어떡해'가 맞습니다."},
    {"q": "그의 말은 ___ 거짓말이었다.", "opts": ["드러나게", "들어나게"], "ans": "드러나게", "exp": "숨겨져 있던 것이 보이게 되는 것은 '드러나다'입니다."},
    {"q": "정말 ___ 모양의 자동차구나.", "opts": ["희한한", "희안한"], "ans": "희한한", "exp": "매우 드물고 신기하다는 뜻의 한자어 '희한(稀罕)하다'가 맞습니다."},
    {"q": "오늘 저녁은 김치___이다.", "opts": ["찌개", "찌게"], "ans": "찌개", "exp": "음식 이름에는 주로 '-애'가 붙어요. (예: 찌개, 부대찌개)"},
    {"q": "비가 와서 길이 온통 물로 ___.", "opts": ["덮였다", "덮혔다"], "ans": "덮였다", "exp": "'덮이다'가 기본형이므로 '덮이었다'가 줄어든 '덮였다'가 맞습니다."},
    {"q": "무거운 가방을 ___ 어깨가 아프다.", "opts": ["맸더니", "멨더니"], "ans": "멨더니",
     "exp": "어깨에 걸치는 것은 '메다'입니다. '매다'는 신발 끈을 묶을 때 써요."},
    {"q": "파도가 바위에 세게 ___.", "opts": ["부딪쳤다", "부딪혔다"], "ans": "부딪쳤다", "exp": "능동적으로 강하게 부딪는 것은 '부딪치다'입니다."},
    {"q": "선생님, 내일 학교에서 ___.", "opts": ["봬요", "뵈요"], "ans": "봬요",
     "exp": "'뵈어요'의 줄임말이므로 '봬요'가 맞습니다. ('하'를 넣어 '해요'가 어울리면 '봬요')"},
    {"q": "외출할 때는 문을 꼭 ___.", "opts": ["잠그고", "잠구고"], "ans": "잠그고", "exp": "기본형이 '잠그다'이므로 '잠그고, 잠가'로 활용됩니다."},
    {"q": "큰 시험을 ___ 나니 홀가분하다.", "opts": ["치르고", "치루고"], "ans": "치르고", "exp": "기본형이 '치르다'이므로 '치르고, 치러'가 맞습니다."},
    {"q": "이곳에서는 큰 소리로 떠드는 것을 ___ 주세요.", "opts": ["삼가", "삼가해"], "ans": "삼가", "exp": "기본형이 '삼가다'이므로 '삼가 주세요'가 맞습니다."},
    {"q": "빈칸에 ___ 알맞은 말을 고르시오.", "opts": ["알맞는", "알맞은"], "ans": "알맞은", "exp": "'알맞다'는 형용사이므로 '-은'이 붙어 '알맞은'이 됩니다."},
    {"q": "우리는 ___ 사이가 되었다.", "opts": ["얽히고설킨", "얼키고설킨"], "ans": "얽히고설킨",
     "exp": "'얽히다'와 '설키다'가 합쳐진 말이에요. 본래의 뜻을 살려 '얽히고설킨'으로 적어요."},
    {"q": "그 문제를 ___ 생각해 보았다.", "opts": ["곰곰이", "곰곰히"], "ans": "곰곰이",
     "exp": "'부사'에 '-이'가 붙어 다시 부사가 된 경우로 '곰곰이'가 맞습니다."},
    {"q": "쓰레기를 함부로 버리면 ___.", "opts": ["안대", "안 돼"], "ans": "안 돼", "exp": "'안 돼'가 맞아요!"},
    {"q": "할머니께서는 병이 씻은 듯이 ___.", "opts": ["나으셨다", "낳으셨다"], "ans": "나으셨다", "exp": "병을 고치는 것은 '낫다'의 활용형인 '나으셨다'입니다."},
    {"q": "강아지가 알을 ___?", "opts": ["낳을까", "나을까"], "ans": "낳을까", "exp": "새끼나 알을 몸 밖으로 내놓는 것은 '낳다'입니다."},
    {"q": "이 음식은 입맛에 ___ 않다.", "opts": ["맞지", "맡지"], "ans": "맞지",
     "exp": "맛이나 조건에 어울리는 것은 '맞다'입니다. ('맡다'는 냄새를 맡을 때 쓰여요)"},
    {"q": "비가 ___ 오기 시작했다.", "opts": ["부슬부슬", "부실부실"], "ans": "부슬부슬", "exp": "비나 눈이 조용히 내리는 모양은 '부슬부슬'입니다."},
]

# ── 3. 파스텔 톤 CSS 스타일 (게임용 UI 업데이트) ──────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Jua&family=Nanum+Gothic:wght@400;700&display=swap');

/* 전체 배경: 화사하고 귀여운 파스텔 그라데이션 */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%);
    font-family: 'Nanum Gothic', sans-serif;
}

/* 게임 제목 */
.game-title {
    font-family: 'Jua', sans-serif;
    text-align: center;
    font-size: 3.2rem;
    color: #ff6b81;
    text-shadow: 2px 2px 0px #ffeaa7, 4px 4px 0px #ffcccc;
    margin-bottom: 0px;
}

/* 현재 점수 (연속 정답) */
.score-box {
    text-align: center;
    font-size: 1.8rem;
    color: #ff9f43;
    font-family: 'Jua', sans-serif;
    margin-bottom: 2rem;
    text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
}

/* 퀴즈 문제 박스 */
.question-box {
    background-color: rgba(255, 255, 255, 0.95);
    color: #2f3542;
    padding: 2.5rem;
    border-radius: 25px;
    text-align: center;
    font-size: 1.6rem;
    font-family: 'Jua', sans-serif;
    box-shadow: 0 10px 20px rgba(0,0,0,0.05);
    border: 4px dashed #70a1ff;
    margin-bottom: 2rem;
}

/* 오답 해설 박스 */
.exp-box {
    background-color: #ffffff;
    color: #ff4757;
    padding: 1.5rem;
    border-radius: 15px;
    margin-top: 1rem;
    font-size: 1.1rem;
    text-align: center;
    border: 3px solid #ff6b81;
    box-shadow: 0 5px 15px rgba(0,0,0,0.05);
}

/* 💡 보기 버튼 디자인 완벽 수정 */
div[data-testid="stButton"] > button {
    height: 90px;
    font-size: 1.8rem !important;
    font-family: 'Jua', sans-serif;
    border-radius: 20px;
    background-color: white !important; /* 버튼 배경 무조건 흰색 */
    color: #2f3542 !important; /* 버튼 글씨 무조건 진한 색 (마우스 안 올려도 보임) */
    border: 4px solid #7ed6df !important; /* 귀여운 민트색 테두리 */
    box-shadow: 0 6px 0px #22a6b3 !important; /* 입체감 그림자 */
    transition: all 0.1s ease-in-out;
}

/* 마우스 올렸을 때 액션 */
div[data-testid="stButton"] > button:hover {
    transform: translateY(4px);
    box-shadow: 0 2px 0px #22a6b3 !important;
    background-color: #e0ffff !important;
}

/* 클릭할 때 액션 */
div[data-testid="stButton"] > button:active {
    transform: translateY(6px);
    box-shadow: none !important;
}
</style>
""", unsafe_allow_html=True)

# ── 4. 게임 상태 관리 (Session State) ──────────────────────────────
if 'game_state' not in st.session_state:
    st.session_state.game_state = 'start'  # start, playing, game_over, all_clear
    st.session_state.score = 0
    st.session_state.question_list = []
    st.session_state.current_idx = 0
    st.session_state.wrong_info = {}


# 게임 시작/초기화 함수
def reset_game():
    st.session_state.game_state = 'playing'
    st.session_state.score = 0
    st.session_state.current_idx = 0
    st.session_state.wrong_info = {}

    # 문제은행에서 불필요한 예시 제거 후 30개만 복사하여 섞기
    valid_questions = [q for q in QUESTION_BANK if "ans" in q]
    random.shuffle(valid_questions)
    st.session_state.question_list = valid_questions


# 정답 확인 함수
def check_answer(selected_option, correct_option, explanation):
    if selected_option == correct_option:
        # 정답일 때
        st.session_state.score += 1
        st.session_state.current_idx += 1
        if st.session_state.current_idx >= len(st.session_state.question_list):
            st.session_state.game_state = 'all_clear'
    else:
        # 오답일 때 (서바이벌 종료)
        st.session_state.wrong_info = {
            "selected": selected_option,
            "correct": correct_option,
            "exp": explanation
        }
        st.session_state.game_state = 'game_over'


# ── 5. 화면 렌더링 ────────────────────────────────────────────────
st.markdown("<p class='game-title'>🚀 맞춤법 서바이벌 🚀</p>", unsafe_allow_html=True)

# [상태 1] 시작 화면
if st.session_state.game_state == 'start':
    st.markdown("<div class='question-box' style='font-size: 1.4rem;'>"
                "단 한 번의 실수도 용납되지 않는다! 👻<br>틀릴 때까지 계속되는 무한 맞춤법 서바이벌.<br>"
                "<span style='color:#ff6b81;'>과연 우리 반 최고 기록은 누가 세울 것인가? 🏆</span></div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("✨ 도전하기!", use_container_width=True):
            reset_game()
            st.rerun()

# [상태 2] 게임 진행 중
elif st.session_state.game_state == 'playing':
    score = st.session_state.score
    current_q = st.session_state.question_list[st.session_state.current_idx]

    # 점수 표시
    st.markdown(f"<div class='score-box'>⭐ 현재 연속 정답: {score} 개 ⭐</div>", unsafe_allow_html=True)

    # 문제 표시
    st.markdown(f"<div class='question-box'>Q. {current_q['q']}</div>", unsafe_allow_html=True)

    # 보기 버튼 섞어서 표시
    options = current_q['opts'].copy()
    display_options = options.copy()
    random.shuffle(display_options)

    col1, col2 = st.columns(2)
    with col1:
        if st.button(display_options[0], use_container_width=True):
            check_answer(display_options[0], current_q['ans'], current_q['exp'])
            st.rerun()
    with col2:
        if st.button(display_options[1], use_container_width=True):
            check_answer(display_options[1], current_q['ans'], current_q['exp'])
            st.rerun()

# [상태 3] 게임 오버
elif st.session_state.game_state == 'game_over':
    st.markdown(
        "<h2 style='text-align: center; color: #ff4757; font-family: \"Jua\", sans-serif; font-size: 3rem;'>😭 앗, 틀렸어요! 😭</h2>",
        unsafe_allow_html=True)
    st.markdown(f"<div class='score-box'>최종 기록: <b>{st.session_state.score}</b> 개 연속 정답!</div>", unsafe_allow_html=True)

    info = st.session_state.wrong_info
    st.markdown(f"""
    <div class='exp-box'>
        내가 고른 답: <s>{info['selected']}</s><br>
        <b>올바른 정답: <span style='color: #1e90ff;'>{info['correct']}</span></b><br><br>
        💡 {info['exp']}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔄 다시 도전하기", use_container_width=True):
            reset_game()
            st.rerun()

# [상태 4] 올 클리어 (모든 문제 통과)
elif st.session_state.game_state == 'all_clear':
    st.balloons()
    st.markdown(
        "<h2 style='text-align: center; color: #ff7f50; font-family: \"Jua\", sans-serif; font-size: 3rem;'>🎉 완벽해요! 🎉</h2>",
        unsafe_allow_html=True)
    st.markdown("<div class='question-box'>전설이 탄생했습니다!<br>준비된 모든 문제를 단 한 번의 실수도 없이 완벽하게 맞췄습니다! 👑</div>",
                unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🏠 홈으로 가기", use_container_width=True):
            st.switch_page("app.py")