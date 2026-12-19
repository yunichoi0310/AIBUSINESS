from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title=" 소상공인을 위한 광고비 손익분기 계산기", page_icon="📊", layout="wide")

# ---------- 디자인 (레퍼런스 기준: 파랑 그라데이션 히어로, 흰 콘텐츠, 검은 뉴스 바, 플랫 버튼) ----------
BLUE = "#3B71CA"
BLUE_LIGHT = "#6A99F5"
DARK = "#1A1A1A"
TEXT = "#000000"
SUB = "#666666"

st.markdown(f"""
<style>
    .stApp {{ background-color: #FFFFFF; font-family: "Pretendard", "Noto Sans KR", sans-serif; }}
    [data-testid="stSidebar"] {{ background-color: {DARK}; }}
    [data-testid="stSidebar"] * {{ color: #E0E0E0 !important; }}
    [data-testid="stSidebar"] input {{ color: #1A1A1A !important; }}
    [data-testid="stSidebar"] [data-baseweb="select"] * {{ color: #1A1A1A !important; }}
    .hero {{
        background: linear-gradient(135deg, {BLUE} 0%, {BLUE_LIGHT} 100%);
        border-radius: 8px; padding: 48px 40px; margin-bottom: 16px;
    }}
    .hero h1 {{ color: #FFFFFF; font-size: 40px; font-weight: 800; margin: 0 0 12px 0; }}
    .hero p {{ color: #E0E0E0; font-size: 17px; font-weight: 300; margin: 0; line-height: 1.6; }}
    .newsbar {{
        background: {DARK}; color: #FFFFFF; border-radius: 4px;
        padding: 12px 20px; margin-bottom: 32px; font-size: 14px;
        display: flex; align-items: center; gap: 12px;
    }}
    .newsbar .tag {{ background: {BLUE}; padding: 2px 10px; border-radius: 4px; font-weight: 700; font-size: 12px; }}
    .section-title {{ color: {TEXT}; font-size: 26px; font-weight: 700; margin: 24px 0 4px 0; }}
    .section-sub {{ color: {SUB}; font-size: 15px; margin-bottom: 16px; }}
    .card {{
        background: #FFFFFF; border: 1px solid #E5E5E5; border-radius: 8px;
        padding: 20px; box-shadow: none; text-align: left;
    }}
    .card .label {{ color: {SUB}; font-size: 13px; }}
    .card .value {{ color: {BLUE}; font-size: 28px; font-weight: 800; margin-top: 4px; }}
    .card .hint {{ color: {SUB}; font-size: 13px; margin-top: 6px; }}
    .stButton > button, .stDownloadButton > button {{
        background-color: {BLUE}; color: #FFFFFF; border: none; border-radius: 6px;
        padding: 10px 20px; font-weight: 600;
    }}
    .stButton > button:hover {{ background-color: {BLUE_LIGHT}; color: #FFFFFF; }}
    .stTabs [data-baseweb="tab-list"] {{ gap: 24px; border-bottom: 1px solid #E5E5E5; }}
    .stTabs [aria-selected="true"] {{ color: {BLUE} !important; }}
    .stTabs [data-baseweb="tab-highlight"] {{ background-color: {BLUE} !important; }}
    .stNumberInput input, .stTextInput input {{ border-radius: 6px !important; }}
    .footer {{
        background: {DARK}; color: #E0E0E0; border-radius: 8px;
        padding: 20px 28px; margin-top: 40px; font-size: 13px; line-height: 1.7;
    }}
</style>
""", unsafe_allow_html=True)

CUTOFF = pd.Timestamp("2021-02-22")
CAT_KO = {"influencer": "인플루언서", "media": "미디어(배너)", "search": "검색", "social": "소셜"}
SUM_COLS = ["impressions", "spend", "clicks", "leads", "orders", "revenue"]


# ---------- 1. 비밀번호 ----------
def get_expected_password():
    try:
        return st.secrets["APP_PASSWORD"]
    except Exception:
        return "kmis"


def check_password():
    if st.session_state.get("authed"):
        return True
    st.markdown('<div class="hero"><h1>광고비 손익분기 계산기</h1>'
                '<p>로그인 후 이용할 수 있습니다.</p></div>', unsafe_allow_html=True)
    pw = st.text_input("비밀번호를 입력하세요", type="password")
    if pw:
        if pw == get_expected_password():
            st.session_state["authed"] = True
            st.rerun()
        else:
            st.error("비밀번호가 틀렸습니다.")
    return False


if not check_password():
    st.stop()


# ---------- 2. 데이터 (streamlit_app.py와 같은 폴더의 Marketing.csv 로드) ----------
@st.cache_data
def load_marketing():
    csv_path = Path(__file__).resolve().parent / "Marketing.csv"
    df = pd.read_csv(csv_path)
    df["c_date"] = pd.to_datetime(df["c_date"])
    df["campaign"] = df["campaign_name"].str.lower().str.strip()
    df = df.rename(columns={"mark_spent": "spend"})
    return df


# ---------- 3. 채널별 전환 지표 (광고비 1원당 손님 수 추정에 사용) ----------
def channel_funnel(mkt):
    g = mkt.groupby("category")[["impressions", "spend", "clicks", "leads", "orders", "revenue"]].sum()
    out = pd.DataFrame({
        "광고비": g["spend"],
        "클릭당 비용": g["spend"] / g["clicks"].replace(0, np.nan),
        "클릭→리드(%)": g["leads"] / g["clicks"].replace(0, np.nan) * 100,
        "리드→주문(%)": g["orders"] / g["leads"].replace(0, np.nan) * 100,
        "주문당 매출": g["revenue"] / g["orders"].replace(0, np.nan),
        "ROMI(%)": (g["revenue"] - g["spend"]) / g["spend"].replace(0, np.nan) * 100,
    })
    out.index = out.index.map(lambda c: CAT_KO.get(c, c))
    return out


def estimate_customers(budget, funnel_row):
    """광고비 → 클릭 → 리드 → 주문(손님 수) 순으로 추정"""
    cpc = funnel_row["클릭당 비용"]
    c2l = funnel_row["클릭→리드(%)"] / 100
    l2o = funnel_row["리드→주문(%)"] / 100
    if not (cpc > 0 and c2l > 0 and l2o > 0):
        return np.nan
    clicks = budget / cpc
    leads = clicks * c2l
    return leads * l2o


# ---------- 4. 화면 ----------
mkt = load_marketing()
funnel = channel_funnel(mkt)
ch_names = list(funnel.index)

# 사이드바: 사장님 입력
with st.sidebar:
    st.markdown("### 사장님 정보 입력")
    ad_budget = st.number_input("이번 달 광고비 (원)", min_value=0, value=1_000_000, step=50_000)
    unit_price = st.number_input("객단가 (1명당 평균 결제액, 원)", min_value=1, value=20_000, step=1_000)
    cost_rate = st.slider("원가율 (%)", 0, 90, 40)
    channel = st.selectbox("광고 채널", ch_names)
    st.markdown("---")
    st.caption("입력값은 저장되지 않습니다.")

# 히어로 영역
st.markdown(
    '<div class="hero"><h1>광고비, 몇 명이 와야 본전일까요?</h1>'
    '<p>광고비와 객단가만 입력하면 손익분기 손님 수를 계산하고,<br>'
    '과거 채널 데이터로 예상 손님 수 구간을 보여드립니다.</p></div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="newsbar"><span class="tag">NOTICE</span>'
    '<span>본 결과는 인도 시장 2021년 2월 데이터를 바탕으로 한 시뮬레이션입니다. 실제 매출을 보장하지 않습니다.</span></div>',
    unsafe_allow_html=True,
)

# 손익분기 계산
margin_per_customer = unit_price * (1 - cost_rate / 100)  # 손님 1명당 남는 이익
if margin_per_customer > 0:
    breakeven = ad_budget / margin_per_customer
else:
    breakeven = np.nan

sel = funnel.loc[channel]
exp_customers = estimate_customers(ad_budget, sel)
exp_profit = exp_customers * margin_per_customer - ad_budget if pd.notna(exp_customers) else np.nan

tab1, tab2, tab3 = st.tabs(["1. 손익분기 계산", "2. 채널별 예상 손님 수", "3. 데이터 확인"])

with tab1:
    st.markdown('<div class="section-title">손익분기 손님 수</div>'
                '<div class="section-sub">광고비를 회수하려면 최소 이만큼의 손님이 필요합니다.</div>',
                unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="card"><div class="label">손익분기 손님 수</div>'
                    f'<div class="value">{breakeven:,.0f} 명</div>'
                    f'<div class="hint">손님 1명당 남는 이익 {margin_per_customer:,.0f}원 기준</div></div>',
                    unsafe_allow_html=True)
    with c2:
        exp_text = f"{exp_customers:,.0f} 명" if pd.notna(exp_customers) else "계산 불가"
        st.markdown(f'<div class="card"><div class="label">예상 손님 수 ({channel})</div>'
                    f'<div class="value">{exp_text}</div>'
                    f'<div class="hint">과거 채널 전환율 기준 추정</div></div>',
                    unsafe_allow_html=True)
    with c3:
        profit_text = f"{exp_profit:,.0f} 원" if pd.notna(exp_profit) else "계산 불가"
        st.markdown(f'<div class="card"><div class="label">예상 순이익</div>'
                    f'<div class="value">{profit_text}</div>'
                    f'<div class="hint">예상 손님 수 × 1명당 이익 − 광고비</div></div>',
                    unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if pd.notna(exp_customers) and pd.notna(breakeven):
        if exp_customers >= breakeven:
            st.success("예상 손님 수가 손익분기보다 많습니다. 이 채널에 광고비를 쓸 만합니다.")
        else:
            gap = breakeven - exp_customers
            st.warning(f"예상 손님 수가 손익분기보다 약 {gap:,.0f}명 부족합니다. 광고비를 줄이거나 객단가를 올리는 방법을 검토하세요.")

    st.markdown("**광고비 금액별 손익분기 곡선**")
    grid = np.linspace(max(ad_budget * 0.5, 100_000), max(ad_budget * 2, 200_000), 20)
    curve = pd.DataFrame({
        "광고비(원)": grid,
        "손익분기 손님 수": grid / margin_per_customer if margin_per_customer > 0 else np.nan,
        "예상 손님 수": [estimate_customers(b, sel) for b in grid],
    }).set_index("광고비(원)")
    st.line_chart(curve)

with tab2:
    st.markdown('<div class="section-title">채널별 예상 손님 수 비교</div>'
                '<div class="section-sub">같은 광고비를 채널에 쓸 때 예상 손님 수를 비교합니다.</div>',
                unsafe_allow_html=True)
    rows = []
    for name in ch_names:
        est = estimate_customers(ad_budget, funnel.loc[name])
        rows.append({
            "채널": name,
            "예상 손님 수": round(est) if pd.notna(est) else np.nan,
            "손님 1명당 광고비(원)": round(ad_budget / est) if pd.notna(est) and est > 0 else np.nan,
            "예상 순이익(원)": round(est * margin_per_customer - ad_budget) if pd.notna(est) else np.nan,
        })
    comp = pd.DataFrame(rows).sort_values("예상 순이익(원)", ascending=False)
    st.dataframe(comp, hide_index=True, use_container_width=True)
    st.bar_chart(comp.set_index("채널")["예상 손님 수"])
    st.caption("채널별 전환율은 Marketing.csv의 2021년 2월 합계로 계산했습니다. 채널마다 광고 단가와 전환 구조가 다르므로 참고용으로 보세요.")

with tab3:
    st.markdown('<div class="section-title">채널별 전환 지표</div>'
                '<div class="section-sub">예상 계산에 쓰인 원본 지표입니다.</div>',
                unsafe_allow_html=True)
    st.dataframe(funnel.round(2), use_container_width=True)
    st.caption("클릭당 비용, 클릭→리드, 리드→주문 전환율로 광고비에서 손님 수를 거꾸로 추정합니다.")

st.markdown(
    '<div class="footer"><b>안내</b><br>'
    '본 도구는 데이터 기반 시뮬레이션 프로토타입입니다. 인도 시장의 한 달 데이터를 사용했으며, '
    '실제 소상공인 매장의 매출이나 손님 수를 보장하지 않습니다. 인과관계를 증명하지 않습니다.</div>',
    unsafe_allow_html=True,
)
