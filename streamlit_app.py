from pathlib import Path
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="광고비 손익분기 계산기", page_icon="📊", layout="wide")

# ---------- 디자인 (연한 블루-그레이 배경 + 카드 입체감 + 클릭 요소 강조) ----------
BLUE = "#2563EB"
BLUE_DARK = "#1D4ED8"
BLUE_LIGHT = "#60A5FA"
BG_SOFT = "#EEF3FA"
DARK = "#111827"
TEXT = "#0F172A"
SUB = "#475569"

st.markdown(f"""
<style>
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');

    .stApp {{
        background: linear-gradient(180deg, {BG_SOFT} 0%, #F6F9FE 60%, #EEF2F9 100%);
        font-family: "Pretendard", "Noto Sans KR", sans-serif;
        color: {TEXT};
    }}
    #MainMenu, footer {{ visibility: hidden; }}

    .block-container {{
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3.5rem;
    }}

    /* 사이드바 스타일링 */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        border-right: 1px solid #334155;
    }}
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {{
        color: #F1F5F9 !important;
    }}
    [data-testid="stSidebar"] input {{
        color: #0F172A !important;
        background-color: #FFFFFF !important;
        font-weight: 600 !important;
    }}
    [data-testid="stSidebar"] [data-baseweb="select"] > div {{
        background-color: #FFFFFF !important;
        border-radius: 10px !important;
        border: 2px solid {BLUE_LIGHT} !important;
    }}
    [data-testid="stSidebar"] [data-baseweb="select"] * {{
        color: #0F172A !important;
        font-weight: 600 !important;
    }}

    /* 히어로 배너 */
    .hero {{
        background: radial-gradient(circle at 85% 15%, rgba(255,255,255,0.22) 0%, transparent 40%),
                    linear-gradient(135deg, #1E40AF 0%, {BLUE} 55%, #3B82F6 100%);
        border-radius: 20px;
        padding: 40px 42px;
        margin-bottom: 16px;
        box-shadow: 0 18px 40px -16px rgba(37, 99, 235, 0.45);
    }}
    .hero-badge {{
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        color: #FFFFFF;
        font-size: 12px;
        font-weight: 700;
        padding: 5px 12px;
        border-radius: 999px;
        letter-spacing: 0.05em;
        margin-bottom: 12px;
    }}
    .hero h1 {{
        color: #FFFFFF;
        font-size: 36px;
        font-weight: 800;
        margin: 0 0 10px 0;
        letter-spacing: -0.02em;
    }}
    .hero p {{
        color: #E2E8F0;
        font-size: 16px;
        font-weight: 400;
        margin: 0;
        line-height: 1.6;
    }}

    /* 안내 바 */
    .newsbar {{
        background: #FFFFFF;
        color: {TEXT};
        border: 1px solid #CBD5E1;
        border-left: 5px solid {BLUE};
        border-radius: 12px;
        padding: 13px 18px;
        margin-bottom: 24px;
        font-size: 14px;
        display: flex;
        align-items: center;
        gap: 12px;
        box-shadow: 0 4px 14px -6px rgba(15, 23, 42, 0.08);
    }}
    .newsbar .tag {{
        background: #DBEAFE;
        color: {BLUE_DARK};
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 800;
        font-size: 12px;
        flex-shrink: 0;
    }}

    /* 로그인 전용 중앙 카드 */
    .login-card {{
        background: #FFFFFF;
        border: 1px solid #DBE4F0;
        border-radius: 22px;
        padding: 32px 30px 24px 30px;
        box-shadow: 0 20px 45px -18px rgba(37, 99, 235, 0.18);
        margin-top: 12px;
        margin-bottom: 16px;
    }}
    .login-features {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 10px;
        margin: 18px 0 6px 0;
    }}
    .lf-item {{
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 12px 10px;
        text-align: center;
        font-size: 13px;
        font-weight: 600;
        color: #334155;
    }}
    .lf-item b {{
        display: block;
        font-size: 18px;
        margin-bottom: 4px;
    }}

    /* 섹션 타이틀 */
    .section-title {{
        color: {TEXT};
        font-size: 22px;
        font-weight: 800;
        margin: 12px 0 4px 0;
    }}
    .section-sub {{
        color: {SUB};
        font-size: 14.5px;
        margin-bottom: 18px;
    }}

    /* KPI 카드 */
    .card {{
        background: #FFFFFF;
        border: 1px solid #DCE5F2;
        border-top: 4px solid {BLUE};
        border-radius: 16px;
        padding: 22px 22px;
        box-shadow: 0 10px 24px -12px rgba(15, 23, 42, 0.12);
        text-align: left;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}
    .card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 14px 28px -12px rgba(37, 99, 235, 0.22);
    }}
    .card .label {{
        color: {SUB};
        font-size: 13.5px;
        font-weight: 700;
    }}
    .card .value {{
        color: {BLUE_DARK};
        font-size: 30px;
        font-weight: 800;
        margin-top: 6px;
    }}
    .card .hint {{
        color: #64748B;
        font-size: 12.5px;
        margin-top: 8px;
        background: #F8FAFC;
        padding: 6px 10px;
        border-radius: 8px;
    }}

    /* 흰색 패널 컨테이너 */
    .panel-box {{
        background: #FFFFFF;
        border: 1px solid #DCE5F2;
        border-radius: 16px;
        padding: 18px 22px;
        margin-top: 14px;
        box-shadow: 0 8px 20px -12px rgba(15, 23, 42, 0.08);
    }}

    /* 버튼 & 폼 제출 버튼 */
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {{
        background: linear-gradient(135deg, {BLUE} 0%, {BLUE_DARK} 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-size: 15.5px !important;
        font-weight: 700 !important;
        box-shadow: 0 8px 18px -6px rgba(37, 99, 235, 0.55) !important;
        transition: all 0.18s ease !important;
        cursor: pointer !important;
    }}
    .stButton > button p,
    [data-testid="stFormSubmitButton"] > button p {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }}
    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 24px -6px rgba(37, 99, 235, 0.75) !important;
        filter: brightness(1.06);
    }}

    /* 탭(Tab) 알약 버튼 스타일 */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: #DCE6F5;
        padding: 7px;
        border-radius: 14px;
        border-bottom: none !important;
        margin-bottom: 14px;
    }}
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {{
        display: none !important;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: auto !important;
        background: #FFFFFF !important;
        color: #334155 !important;
        border-radius: 10px !important;
        padding: 10px 20px !important;
        font-weight: 700 !important;
        font-size: 14.5px !important;
        border: 1px solid #CBD5E1 !important;
        transition: all 0.15s ease !important;
    }}
    .stTabs [data-baseweb="tab"]:hover {{
        border-color: {BLUE} !important;
        color: {BLUE} !important;
        background: #F8FAFF !important;
    }}
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, {BLUE} 0%, {BLUE_DARK} 100%) !important;
        color: #FFFFFF !important;
        border-color: transparent !important;
        box-shadow: 0 6px 16px -6px rgba(37, 99, 235, 0.6) !important;
    }}
    .stTabs [aria-selected="true"] p {{
        color: #FFFFFF !important;
    }}

    /* 입력창 테두리 및 포커스 효과 */
    .stNumberInput input, .stTextInput input {{
        border-radius: 10px !important;
        border: 1.5px solid #94A3B8 !important;
        padding: 10px 14px !important;
        background-color: #FFFFFF !important;
    }}
    .stNumberInput input:focus, .stTextInput input:focus {{
        border-color: {BLUE} !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.2) !important;
    }}

    .footer {{
        background: #1E293B;
        color: #CBD5E1;
        border-radius: 16px;
        padding: 20px 26px;
        margin-top: 36px;
        font-size: 13px;
        line-height: 1.7;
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

    _, center_col, _ = st.columns([1, 1.5, 1])
    with center_col:
        st.markdown(
            '<div class="hero" style="padding:36px 32px;text-align:center;">'
            '<span class="hero-badge">📊 AI BUSINESS SIMULATOR</span>'
            '<h1 style="font-size:32px;">광고비 손익분기 계산기</h1>'
            '<p style="font-size:15px;">우리 매장 광고비, 최소 몇 명의 손님이 와야 본전인지 바로 계산해 보세요.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="login-card">'
            '<div style="font-size:16px;font-weight:800;color:#0F172A;">🔒 접속 인증</div>'
            '<div style="font-size:13.5px;color:#64748B;margin-top:4px;">'
            '비밀번호를 입력하고 아래 파란색 시작 버튼을 클릭하세요.</div>'
            '<div class="login-features">'
            '<div class="lf-item"><b>🧮</b>손익분기 역산</div>'
            '<div class="lf-item"><b>📈</b>예상 손님 추정</div>'
            '<div class="lf-item"><b>⚖️</b>4대 채널 비교</div>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        with st.form("login_form"):
            pw = st.text_input("비밀번호 입력", type="password", placeholder="비밀번호를 입력하세요")
            submitted = st.form_submit_button("🚀 계산기 시작하기  →", use_container_width=True)
            if submitted:
                if pw.strip() == get_expected_password():
                    st.session_state["authed"] = True
                    st.rerun()
                else:
                    st.error("비밀번호가 틀렸습니다. 다시 확인해 주세요.")
    return False


if not check_password():
    st.stop()


# ---------- 2. 데이터 ----------
@st.cache_data
def load_marketing():
    csv_path = Path(__file__).resolve().parent / "Marketing.csv"
    df = pd.read_csv(csv_path)
    df["c_date"] = pd.to_datetime(df["c_date"])
    df["campaign"] = df["campaign_name"].str.lower().str.strip()
    df = df.rename(columns={"mark_spent": "spend"})
    return df


# ---------- 3. 채널별 전환 지표 ----------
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
    st.markdown("### 🛠️ 사장님 조건 설정")
    st.caption("아래 입력값을 바꾸면 우측 계산 결과가 즉시 업데이트됩니다.")
    ad_budget = st.number_input("💰 이번 달 광고비 (원)", min_value=0, value=1_000_000, step=50_000)
    unit_price = st.number_input("🧾 객단가 (1명당 결제액, 원)", min_value=1, value=20_000, step=1_000)
    cost_rate = st.slider("📦 원가율 (%)", 0, 90, 40)
    channel = st.selectbox("📢 광고 채널 선택 (클릭)", ch_names)
    st.markdown("---")
    st.caption("※ 입력하신 정보는 별도로 저장되지 않습니다.")

# 히어로 영역
st.markdown(
    '<div class="hero">'
    '<span class="hero-badge">📊 AD BREAK-EVEN CALCULATOR</span>'
    '<h1>광고비, 몇 명이 와야 본전일까요?</h1>'
    '<p>왼쪽 메뉴에서 <b>광고비·객단가·원가율·채널</b>을 조정해 보세요.<br>'
    '손익분기 손님 수와 과거 채널 전환율 기반 예상 손님 수를 즉시 비교해 드립니다.</p></div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="newsbar"><span class="tag">NOTICE</span>'
    '<span>본 결과는 인도 시장 2021년 2월 캠페인 데이터를 바탕으로 한 시뮬레이션입니다. 실제 매장 매출을 단정하지 않습니다.</span></div>',
    unsafe_allow_html=True,
)

# 손익분기 계산
margin_per_customer = unit_price * (1 - cost_rate / 100)
if margin_per_customer > 0:
    breakeven = ad_budget / margin_per_customer
else:
    breakeven = np.nan

sel = funnel.loc[channel]
exp_customers = estimate_customers(ad_budget, sel)
exp_profit = exp_customers * margin_per_customer - ad_budget if pd.notna(exp_customers) else np.nan

tab1, tab2, tab3 = st.tabs([
    "🧮  1. 손익분기 계산",
    "📊  2. 채널별 예상 손님 수 비교",
    "🗂️  3. 원본 데이터 지표 확인",
])

with tab1:
    st.markdown('<div class="section-title">손익분기 손님 수 진단</div>'
                '<div class="section-sub">광고비를 회수하려면 최소 몇 명의 결제 손님이 필요한지 보여줍니다.</div>',
                unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="card"><div class="label">🎯 손익분기 손님 수</div>'
                    f'<div class="value">{breakeven:,.0f} 명</div>'
                    f'<div class="hint">손님 1명당 순마진 {margin_per_customer:,.0f}원 기준</div></div>',
                    unsafe_allow_html=True)
    with c2:
        exp_text = f"{exp_customers:,.0f} 명" if pd.notna(exp_customers) else "계산 불가"
        st.markdown(f'<div class="card"><div class="label">👥 예상 손님 수 ({channel})</div>'
                    f'<div class="value">{exp_text}</div>'
                    f'<div class="hint">과거 {channel} 채널 전환율 기준 추정</div></div>',
                    unsafe_allow_html=True)
    with c3:
        profit_text = f"{exp_profit:,.0f} 원" if pd.notna(exp_profit) else "계산 불가"
        st.markdown(f'<div class="card"><div class="label">💵 예상 순이익</div>'
                    f'<div class="value">{profit_text}</div>'
                    f'<div class="hint">예상 손님 수 × 1명당 이익 − 광고비</div></div>',
                    unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if pd.notna(exp_customers) and pd.notna(breakeven):
        if exp_customers >= breakeven:
            st.success("✅ 예상 손님 수가 손익분기보다 많습니다. 선택한 채널에 광고비 집행을 긍정적으로 검토해 볼 만합니다.")
        else:
            gap = breakeven - exp_customers
            st.warning(f"⚠️ 예상 손님 수가 손익분기보다 약 {gap:,.0f}명 부족합니다. 광고비를 줄이거나 객단가를 올리는 방안을 검토하세요.")

    st.markdown('<div class="panel-box">', unsafe_allow_html=True)
    st.markdown("**📈 광고비 금액별 손익분기 vs 예상 손님 수 곡선**")
    grid = np.linspace(max(ad_budget * 0.5, 100_000), max(ad_budget * 2, 200_000), 20)
    curve = pd.DataFrame({
        "광고비(원)": grid,
        "손익분기 손님 수": grid / margin_per_customer if margin_per_customer > 0 else np.nan,
        "예상 손님 수": [estimate_customers(b, sel) for b in grid],
    }).set_index("광고비(원)")
    st.line_chart(curve)
    st.markdown('</div>', unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="section-title">채널별 예상 손님 수 비교</div>'
                '<div class="section-sub">동일한 광고비를 4개 채널에 각각 집행했을 때의 기대 성과를 비교합니다.</div>',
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

    # 가로 글자(labelAngle=0) + 수치 라벨이 적용된 막대그래프
    comp_valid = comp.dropna(subset=["예상 손님 수"])
    base = alt.Chart(comp_valid).encode(
        x=alt.X(
            "채널:N",
            sort="-y",
            axis=alt.Axis(
                labelAngle=0,
                title=None,
                labelFontSize=14,
                labelFontWeight="bold",
                labelPadding=10,
            ),
        ),
        y=alt.Y(
            "예상 손님 수:Q",
            axis=alt.Axis(title="예상 손님 수 (명)", titleFontSize=13),
        ),
        tooltip=["채널", "예상 손님 수", "손님 1명당 광고비(원)", "예상 순이익(원)"],
    )
    bars = base.mark_bar(
        color=BLUE,
        cornerRadiusTopLeft=8,
        cornerRadiusTopRight=8,
        size=64,
    )
    labels = base.mark_text(
        dy=-12,
        fontSize=13,
        fontWeight="bold",
        color=TEXT,
    ).encode(text=alt.Text("예상 손님 수:Q", format=",.0f"))

    chart = (
        (bars + labels)
        .properties(height=360)
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, use_container_width=True)
    st.caption("채널별 전환율은 Marketing.csv의 2021년 2월 합계로 계산했습니다. 채널마다 광고 단가와 전환 구조가 다르므로 참고용으로 보세요.")

with tab3:
    st.markdown('<div class="section-title">채널별 전환 지표 (원본 퍼널)</div>'
                '<div class="section-sub">예상 손님 수 역산에 사용된 채널별 집계 데이터입니다.</div>',
                unsafe_allow_html=True)
    st.dataframe(funnel.round(2), use_container_width=True)
    st.caption("클릭당 비용, 클릭→리드, 리드→주문 전환율로 광고비에서 손님 수를 거꾸로 추정합니다.")

st.markdown(
    '<div class="footer"><b>📌 이용 안내 및 한계 고지</b><br>'
    '본 도구는 데이터 기반 의사결정 시뮬레이션 프로토타입입니다. 인도 시장의 2021년 2월 데이터를 사용했으며, '
    '실제 소상공인 매장의 매출이나 방문 손님 수를 보장하거나 인과관계를 증명하지 않습니다.</div>',
    unsafe_allow_html=True,
)
