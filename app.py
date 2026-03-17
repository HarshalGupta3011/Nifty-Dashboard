import streamlit as st
from utils import get_kite_client, authenticate_kite, fetch_historical_data
from style_utils import add_futuristic_ui, landing_page_animation
from components import render_mtm_bar, render_order_widget, render_mini_chart, render_sidebar_status
import datetime
import os

st.set_page_config(
    page_title="Nifty Pro Terminal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

add_futuristic_ui()
landing_page_animation()

kite = get_kite_client()

# --- Sidebar Logic ---
st.sidebar.header("🛡️ SYSTEM ACCESS")
def is_session_valid(kite):
    if not kite or not hasattr(kite, 'access_token') or not kite.access_token:
        return False
    try:
        kite.profile()
        return True
    except Exception:
        return False

has_access_token = is_session_valid(kite)

if not has_access_token:
    st.sidebar.warning("AUTHENTICATION REQUIRED")
    try:
        login_url = kite.login_url() if kite else "#"
        st.sidebar.markdown(f"[**INITIATE LOGIN**]({login_url})", unsafe_allow_html=True)
    except:
        st.sidebar.error("CHECK API KEY")
        
    request_token = st.sidebar.text_input("TOKEN", type="password")
    if st.sidebar.button("ESTABLISH LINK"):
        if request_token:
            authenticate_kite(request_token)
            st.rerun()
else:
    render_sidebar_status(kite)
    if st.sidebar.button("TERMINATE SESSION"):
        st.session_state.kite = None
        st.rerun()

# --- Main Dashboard ---
st.title("⚡ COMMAND CENTER")

if has_access_token:
    # 1. Global MTM Bar
    render_mtm_bar(kite)
    
    col_main, col_side = st.columns([2, 1])
    
    with col_main:
        # 2. Live Market Pulse
        st.markdown("### 📡 MARKET PULSE")
        c1, c2 = st.columns(2)
        
        # Mini Chart 1: Nifty 50
        with c1:
            try:
                to_date = datetime.datetime.now()
                from_date = to_date - datetime.timedelta(days=2)
                # Nifty 50 token: 256265
                df_nifty = fetch_historical_data(kite, 256265, from_date, to_date, "minute")
                render_mini_chart(df_nifty, "NIFTY 50 INDEX")
            except:
                st.info("Awaiting Nifty Data...")

        # Mini Chart 2: Bank Nifty
        with c2:
            try:
                # Bank Nifty token: 260105
                df_banknifty = fetch_historical_data(kite, 260105, from_date, to_date, "minute")
                render_mini_chart(df_banknifty, "BANK NIFTY INDEX")
            except:
                st.info("Awaiting Bank Nifty Data...")

        # 3. Active Positions Summary
        st.markdown("### 📋 ACTIVE POSITIONS")
        try:
            positions = kite.positions().get('net', [])
            if positions:
                df_pos = pd.DataFrame(positions)[['tradingsymbol', 'product', 'quantity', 'last_price', 'pnl']]
                st.dataframe(df_pos, use_container_width=True, hide_index=True)
            else:
                st.info("No active positions in current sector.")
        except:
            st.error("Failed to sync positions.")

    with col_side:
        # 4. Quick Execution Widget
        render_order_widget(kite)
        
        # 5. Live Feed / Stats
        st.markdown("### 📊 ACCOUNT STATS")
        try:
            margins = kite.margins().get('equity', {})
            st.metric("UTILIZATION", f"{margins.get('utilised', {}).get('debits', 0)/margins.get('available', {}).get('cash', 1)*100:.1f}%")
            st.metric("REALIZED P&L", f"₹ {margins.get('utilised', {}).get('m2m_realised', 0):.2f}")
        except:
            pass

else:
    st.info("Awaiting system authentication. Use the sidebar to establish a secure link.")
    st.image("https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExM3N2eHB3Y3N4Znd4Znd4Znd4Znd4Znd4Znd4Znd4Znd4Znd4Znd4JmVwPXYxX2ludGVybmFsX2dpZl9ieV9pZCZjdD1n/3o7TKSjP7X6N3M2hM4/giphy.gif", width=800)
