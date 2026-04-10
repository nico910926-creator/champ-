import streamlit as st

# --- 1. 頁面基本設定 ---
st.set_page_config(page_title="宸品團隊 CHAMP - 買房資金精算機", page_icon="🏠", layout="centered")

# --- 2. 注入宸品品牌 CSS 美化 ---
st.markdown("""
    <style>
    /* 全局背景與字體 */
    .stApp { background-color: #fcf9f8; font-family: '微軟正黑體', sans-serif; }
    
    /* 標題顏色 */
    h1, h2, h3 { color: #b25d38 !important; }
    
    /* 按鈕美化 */
    .stButton>button {
        background-color: #b25d38;
        color: white;
        border-radius: 8px;
        width: 100%;
        font-size: 1.1rem;
        font-weight: bold;
        padding: 10px 0;
        transition: all 0.3s;
        border: none;
    }
    .stButton>button:hover { background-color: #964d2d; box-shadow: 0 4px 10px rgba(178, 93, 56, 0.3); transform: translateY(-2px); }
    
    /* 試算結果卡片 */
    .result-card {
        background-color: #ffffff;
        padding: 25px;
        border-radius: 12px;
        border-top: 5px solid #b25d38;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-top: 20px;
    }
    
    /* 明細列表排版 */
    .fee-row { display: flex; justify-content: space-between; border-bottom: 1px dashed #eee; padding: 10px 0; color: #444; }
    .fee-row:last-child { border-bottom: none; }
    .fee-highlight { font-size: 1.1rem; font-weight: bold; color: #2c3e50; }
    
    /* 總金額特寫 */
    .total-box {
        background: #eaf3e5;
        border-left: 5px solid #8bb373;
        padding: 15px;
        border-radius: 8px;
        margin-top: 15px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .total-box .price { font-size: 1.5rem; font-weight: bold; color: #b25d38; }
    
    /* 頁尾資訊 */
    .footer { text-align: center; margin-top: 50px; font-size: 0.9rem; color: #888; }
    </style>
    """, unsafe_allow_html=True)

# --- 3. 頂部 Logo 與標題 ---
try:
    # 如果資料夾內有 logo.png 就會顯示
    st.image("logo.png", width=220)
except:
    st.markdown("<h1>宸品團隊 CHAMP</h1>", unsafe_allow_html=True)

st.markdown("### 💰 購屋資金與隱藏成本一鍵精算")
st.caption("透明化所有購屋雜費，為您規劃最穩健的成家藍圖")

# --- 4. 預設方案資料庫 ---
presets = {
    "✨ 新青安專案": {"ltv": 80, "years": 40, "grace": 5, "rate": 1.775},
    "👤 一般首購": {"ltv": 80, "years": 30, "grace": 3, "rate": 2.06},
    "🏢 非首購貸款": {"ltv": 70, "years": 20, "grace": 0, "rate": 2.18}
}

# --- 5. 互動輸入表單 ---
choice = st.radio("一鍵套用貸款專案", list(presets.keys()), horizontal=True)
p = presets[choice]

st.markdown("---")

col1, col2 = st.columns(2)
with col1:
    price_wan = st.number_input("房屋成交價 (萬元)", value=1500, step=50)
    ltv = st.number_input("貸款成數 (%)", value=p["ltv"], step=5)
    years = st.number_input("貸款年限 (年)", value=p["years"], step=1)

with col2:
    rate = st.number_input("貸款利率 (%)", value=p["rate"], step=0.01, format="%.3f")
    grace_years = st.number_input("寬限期 (年)", value=p["grace"], step=1)
    tax_wan = st.number_input("契稅/印花/保險 (萬元)", value=5, help="實報實銷，建議抓 3~8 萬")

# --- 6. 核心計算邏輯 ---
# 基礎換算
loan_wan = price_wan * (ltv / 100)
down_wan = price_wan - loan_wan
loan_amt = loan_wan * 10000
monthly_rate = (rate / 100) / 12
total_months = years * 12
grace_months = grace_years * 12
repay_months = total_months - grace_months

# 房貸月還款計算
grace_pay = loan_amt * monthly_rate
if repay_months > 0:
    pow_val = (1 + monthly_rate) ** repay_months
    normal_pay = loan_amt * (monthly_rate * pow_val) / (pow_val - 1)
else:
    normal_pay = 0

# 買方隱藏費用精算 (依據不動產費用文件)
agency_fee = (price_wan * 10000) * 0.02           # 仲介費 2%
escrow_fee = (price_wan * 10000) * 0.0003         # 履保費 萬分之3
scrivener_total = 1000 + 1500 + 14000 + 5000      # 簽約+實登+過戶(一地一建)+設定
setup_tax = (loan_amt * 1.2) * 0.001              # 地政設定規費
other_costs = tax_wan * 10000

total_extra_fees = agency_fee + escrow_fee + scrivener_total + setup_tax + other_costs
total_cash_needed = (down_wan * 10000) + total_extra_fees

# --- 7. 生成報告按鈕與顯示區 ---
if st.button("立即生成專屬試算報告"):
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 房貸看板
    c1, c2 = st.columns(2)
    c1.metric("前期待繳 (寬限期內)", f"{int(grace_pay):,} 元 / 月")
    c2.metric("後期待繳 (寬限期後)", f"{int(normal_pay):,} 元 / 月")

    # 明細卡片
    st.markdown(f"""
    <div class="result-card">
        <h3 style="margin-top:0;">💼 買方購屋成本明細</h3>
        <p style="font-size:0.85rem; color:#888; margin-top:-10px;">(依實際成交價與常規代書收費自動計算)</p>
        
        <div class="fee-row fee-highlight">
            <span>🏠 房屋自備頭期款</span><span>{down_wan:,.0f} 萬元</span>
        </div>
        <div class="fee-row">
            <span>仲介服務費 (2%)</span><span>{int(agency_fee):,} 元</span>
        </div>
        <div class="fee-row">
            <span>履約保證費 (萬分之3)</span><span>{int(escrow_fee):,} 元</span>
        </div>
        <div class="fee-row">
            <span>代書費 (含簽約/實登/過戶/設定)</span><span>{int(scrivener_total):,} 元</span>
        </div>
        <div class="fee-row">
            <span>地政設定規費 (貸款1.2倍*0.1%)</span><span>{int(setup_tax):,} 元</span>
        </div>
        <div class="fee-row">
            <span>稅捐/保險雜項 (依上方估算)</span><span>{int(other_costs):,} 元</span>
        </div>
        
        <div class="total-box">
            <div>
                <strong style="color:#2c4c1d;">🔥 簽約到交屋需準備總現金</strong><br>
                <span style="font-size:0.85rem; color:#555;">(含頭期款 + 上述所有購屋雜費)</span>
            </div>
            <div class="price">{total_cash_needed/10000:,.2f} 萬元</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- 8. 頁尾聯絡資訊 ---
st.markdown("""
<div class="footer">
    專業商務 | 卡通溫馨<br>
    <strong>歡迎找張宸嘉 0966-668-950 賞屋</strong><br>
    Instagram: <a href="https://instagram.com/champ.estate" target="_blank" style="color:#b25d38;">@champ.estate</a>
</div>
""", unsafe_allow_html=True)