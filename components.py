import streamlit as st
import pandas as pd
import plotly.graph_objects as go

def render_mtm_bar(kite):
    """
    Renders a high-end horizontal MTM and Margin bar at the top of the app.
    """
    try:
        margins = kite.margins()
        positions = kite.positions()
        equity = margins.get('equity', {})
        net_pos = positions.get("net", [])
        
        total_pnl = sum(p['pnl'] for p in net_pos)
        cash = equity.get('available', {}).get('cash', 0)
        used = equity.get('utilised', {}).get('debits', 0)
        
        pnl_color = "#00ff88" if total_pnl >= 0 else "#ff3366"
        
        st.markdown(
            f"""
            <div style="display: flex; justify-content: space-between; align-items: center; 
                        background: rgba(0, 243, 255, 0.05); padding: 10px 20px; border-radius: 10px; 
                        border: 1px solid rgba(0, 243, 255, 0.2); margin-bottom: 20px;">
                <div style="text-align: left;">
                    <span style="color: #888; font-size: 0.8rem; text-transform: uppercase;">Total MTM</span><br>
                    <span style="color: {pnl_color}; font-size: 1.5rem; font-weight: bold; font-family: 'Orbitron';">
                        ₹ {total_pnl:,.2f}
                    </span>
                </div>
                <div style="text-align: center;">
                    <span style="color: #888; font-size: 0.8rem; text-transform: uppercase;">Available Cash</span><br>
                    <span style="color: #fff; font-size: 1.2rem; font-family: 'Orbitron';">₹ {cash:,.2f}</span>
                </div>
                <div style="text-align: right;">
                    <span style="color: #888; font-size: 0.8rem; text-transform: uppercase;">Margin Used</span><br>
                    <span style="color: #00d2ff; font-size: 1.2rem; font-family: 'Orbitron';">₹ {used:,.2f}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    except Exception:
        st.info("Log in to view live MTM & Margins")

def render_order_widget(kite):
    """
    A compact, futuristic order entry form that can be embedded anywhere.
    """
    with st.container():
        st.markdown("### ⚡ QUICK EXECUTION")
        with st.form("quick_order_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            symbol = col1.text_input("SYMBOL", placeholder="e.g. NIFTY 50", label_visibility="collapsed")
            qty = col2.number_input("QTY", min_value=1, step=1, label_visibility="collapsed")
            
            o_type = st.segmented_control("ORDER TYPE", ["MARKET", "LIMIT", "SL"], default="MARKET")
            side = st.radio("SIDE", ["BUY", "SELL"], horizontal=True, label_visibility="collapsed")
            
            price = 0.0
            if o_type in ["LIMIT", "SL"]:
                price = st.number_input("PRICE", step=0.05, label_visibility="collapsed")
            
            submit = st.form_submit_button("TRANSMIT ORDER", use_container_width=True)
            
            if submit and symbol:
                try:
                    # In a real app, you'd map the symbol to exchange/variety
                    # This is a simplified design-focused version
                    st.toast(f"Transmitting {side} {qty} {symbol}...", icon="⚡")
                    # kite.place_order(...) logic would go here
                except Exception as e:
                    st.error(f"Error: {e}")

def render_mini_chart(df, title="NIFTY 50"):
    """
    Renders a compact, high-performance line chart for the dashboard overview.
    """
    if df.empty: return
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df.index, y=df['close'], 
        fill='tozeroy',
        line=dict(color='#00f3ff', width=2),
        fillcolor='rgba(0, 243, 255, 0.1)'
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(family='Orbitron', size=14, color='#00f3ff')),
        margin=dict(l=0, r=0, t=30, b=0),
        height=200,
        xaxis_visible=False,
        yaxis_visible=True,
        yaxis=dict(gridcolor='rgba(255,255,255,0.05)', zeroline=False),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        template="plotly_dark"
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

def render_sidebar_status(kite):
    """
    Enhanced sidebar with user profile and connection status.
    """
    try:
        profile = kite.profile()
        st.sidebar.markdown(
            f"""
            <div style="background: rgba(0, 243, 255, 0.1); padding: 15px; border-radius: 10px; border-left: 4px solid #00f3ff;">
                <p style="margin:0; font-size:0.7rem; color:#888; text-transform:uppercase;">Operator</p>
                <p style="margin:0; font-size:1.1rem; color:#00f3ff; font-weight:bold; font-family:'Orbitron';">{profile.get('user_name')}</p>
                <p style="margin-top:5px; font-size:0.7rem; color:#00ff88;">● CONNECTION ACTIVE</p>
            </div>
            """,
            unsafe_allow_html=True
        )
    except:
        st.sidebar.error("SYSTEM OFFLINE")
