import os
import threading
import pandas as pd
from kiteconnect import KiteConnect, KiteTicker
from dotenv import load_dotenv, set_key
import streamlit as st
from datetime import datetime

# Load variables
load_dotenv()

ENV_PATH = ".env"
API_KEY = os.getenv("KITE_API_KEY")
API_SECRET = os.getenv("KITE_API_SECRET")
ACCESS_TOKEN = os.getenv("KITE_ACCESS_TOKEN")
TOKEN_DATE = os.getenv("KITE_TOKEN_DATE")

def get_kite_client():
    if not API_KEY or API_KEY == "your_api_key_here":
        return None
        
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    # Check if the token is from today
    is_today = (TOKEN_DATE == today_str)
    
    if "kite" not in st.session_state:
        kite = KiteConnect(api_key=API_KEY)
        
        # Only use access token if it's from today
        if is_today and ACCESS_TOKEN and ACCESS_TOKEN != "your_access_token_here":
            kite.set_access_token(ACCESS_TOKEN)
            try:
                # Test the token
                kite.profile()
                st.session_state.kite = kite
            except Exception:
                # Token expired or invalid even if date matched
                st.session_state.kite = kite
        else:
            # Force new login for a new day
            st.session_state.kite = kite
            
    return st.session_state.kite

def authenticate_kite(request_token):
    kite = KiteConnect(api_key=API_KEY)
    try:
        data = kite.generate_session(request_token, api_secret=API_SECRET)
        access_token = data["access_token"]
        today_str = datetime.now().strftime("%Y-%m-%d")
        
        kite.set_access_token(access_token)
        st.session_state.kite = kite
        
        # Update .env using set_key for cleaner management
        set_key(ENV_PATH, "KITE_ACCESS_TOKEN", access_token)
        set_key(ENV_PATH, "KITE_TOKEN_DATE", today_str)
        
        # Also update global variables for immediate use in current run
        global ACCESS_TOKEN, TOKEN_DATE
        ACCESS_TOKEN = access_token
        TOKEN_DATE = today_str
            
        return access_token
    except Exception as e:
        st.error(f"Authentication failed: {e}")
        return None

def fetch_historical_data(kite, instrument_token, from_date, to_date, interval='minute'):
    try:
        data = kite.historical_data(instrument_token, from_date, to_date, interval)
        df = pd.DataFrame(data)
        if not df.empty:
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
        return df
    except Exception as e:
        st.error(f"Error fetching historical data: {e}")
        return pd.DataFrame()

def start_ticker(access_token, tokens_to_subscribe):
    if "ticker_thread" in st.session_state and st.session_state.ticker_thread.is_alive():
        return # Already running

    kws = KiteTicker(API_KEY, access_token)

    def on_ticks(ws, ticks):
        if "live_ticks" not in st.session_state:
            st.session_state.live_ticks = {}
        for tick in ticks:
            st.session_state.live_ticks[tick['instrument_token']] = tick

    def on_connect(ws, response):
        ws.subscribe(tokens_to_subscribe)
        ws.set_mode(ws.MODE_FULL, tokens_to_subscribe)

    def on_close(ws, code, reason):
        pass
        
    kws.on_ticks = on_ticks
    kws.on_connect = on_connect
    kws.on_close = on_close

    def run_ticker():
        kws.connect(threaded=True)

    thread = threading.Thread(target=run_ticker)
    thread.daemon = True
    thread.start()
    st.session_state.ticker_thread = thread
    st.session_state.kws = kws

def get_instrument_token(kite, tradingsymbol, exchange="NSE"):
    if "instruments" not in st.session_state:
        try:
            st.session_state.instruments = pd.DataFrame(kite.instruments())
        except Exception as e:
            st.error(f"Failed to fetch instruments: {e}")
            return None
    
    df = st.session_state.instruments
    match = df[(df['tradingsymbol'] == tradingsymbol) & (df['exchange'] == exchange)]
    if not match.empty:
        return match.iloc[0]['instrument_token']
    return None
