import numpy as np
from scipy.stats import norm
from datetime import datetime

def black_scholes(S, K, T, r, sigma, option_type='CE'):
    """
    S: spot price
    K: strike price
    T: time to expiration in years
    r: risk-free interest rate (e.g. 0.07 for 7%)
    sigma: volatility (e.g. 0.15 for 15%)
    """
    if T <= 0:
        if option_type == 'CE':
            return max(0, S - K), 0, 0, 0, 0
        else:
            return max(0, K - S), 0, 0, 0, 0
            
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    if option_type == 'CE':
        price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
        delta = norm.cdf(d1)
        theta = -(S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) - r * K * np.exp(-r * T) * norm.cdf(d2)
    else:
        price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
        delta = norm.cdf(d1) - 1
        theta = -(S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) + r * K * np.exp(-r * T) * norm.cdf(-d2)
        
    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    vega = S * norm.pdf(d1) * np.sqrt(T)
    
    return price, delta, gamma, theta / 365, vega / 100 # Normalized theta/vega

def calculate_greeks(spot, strike, expiry_date, iv, option_type='CE'):
    # Calculate T (time to expiry in years)
    today = datetime.now()
    if isinstance(expiry_date, str):
        expiry = datetime.strptime(expiry_date, "%Y-%m-%d")
    else:
        expiry = datetime.combine(expiry_date, datetime.min.time())
        
    time_delta = expiry - today
    T = max(0, time_delta.days + time_delta.seconds/86400) / 365
    
    r = 0.07 # Assume 7% risk-free rate
    sigma = iv / 100
    
    return black_scholes(spot, strike, T, r, sigma, option_type)
