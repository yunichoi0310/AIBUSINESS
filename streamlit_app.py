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
        box-shadow: 0 20px 45px -18px rgba(37
