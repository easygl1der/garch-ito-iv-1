import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from math import sqrt

def load_intraday_data(file_path):
    """
    Load intraday data from CSV file
    Expected format: timestamp, open, high, low, close, volume
    """
    df = pd.read_csv(file_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df.set_index('timestamp', inplace=True)
    return df

def calculate_returns(prices):
    """Calculate log returns from price series"""
    return np.log(prices / prices.shift(1)).dropna()

def realized_volatility(returns, window=None, annualize=True):
    """
    Calculate realized volatility (sum of squared returns)
    
    Parameters:
    - returns: Series of returns
    - window: Optional rolling window size
    - annualize: If True, annualize the volatility
    
    Returns:
    - Realized volatility series
    """
    if window:
        vol = returns.rolling(window=window).apply(lambda x: np.sqrt(np.sum(x**2)))
    else:
        vol = np.sqrt(np.sum(returns**2))
    
    # Annualize based on number of 5-min intervals in a trading day
    # Assuming 6.5 trading hours = 80 five-minute intervals
    if annualize:
        if window:
            vol = vol * np.sqrt(80 * 252 / window)
        else:
            vol = vol * np.sqrt(80 * 252 / len(returns))
    
    return vol

def parkinson_volatility(high, low, window=None, annualize=True):
    """
    Calculate Parkinson volatility estimator
    
    Parameters:
    - high: Series of high prices
    - low: Series of low prices
    - window: Optional rolling window size
    - annualize: If True, annualize the volatility
    
    Returns:
    - Parkinson volatility series
    """
    hl_ratio = np.log(high / low)**2
    factor = 1.0 / (4.0 * np.log(2.0))
    
    if window:
        vol = np.sqrt(factor * hl_ratio.rolling(window=window).sum() / window)
    else:
        vol = np.sqrt(factor * hl_ratio.mean())
    
    if annualize:
        vol = vol * np.sqrt(80 * 252)
    
    return vol

def garman_klass_volatility(open_price, high, low, close, window=None, annualize=True):
    """
    Calculate Garman-Klass volatility estimator
    
    Parameters:
    - open_price: Series of open prices
    - high: Series of high prices
    - low: Series of low prices
    - close: Series of close prices
    - window: Optional rolling window size
    - annualize: If True, annualize the volatility
    
    Returns:
    - Garman-Klass volatility series
    """
    log_hl = np.log(high / low)**2
    log_co = np.log(close / open_price)**2
    
    if window:
        estimator = 0.5 * log_hl.rolling(window=window).sum() - (2 * np.log(2) - 1) * log_co.rolling(window=window).sum()
        vol = np.sqrt(estimator / window)
    else:
        estimator = 0.5 * log_hl.mean() - (2 * np.log(2) - 1) * log_co.mean()
        vol = np.sqrt(estimator)
    
    if annualize:
        vol = vol * np.sqrt(80 * 252)
    
    return vol

def rogers_satchell_volatility(open_price, high, low, close, window=None, annualize=True):
    """
    Calculate Rogers-Satchell volatility estimator
    
    Parameters:
    - open_price: Series of open prices
    - high: Series of high prices
    - low: Series of low prices
    - close: Series of close prices
    - window: Optional rolling window size
    - annualize: If True, annualize the volatility
    
    Returns:
    - Rogers-Satchell volatility series
    """
    term1 = np.log(high / close) * np.log(high / open_price)
    term2 = np.log(low / close) * np.log(low / open_price)
    
    if window:
        estimator = (term1 + term2).rolling(window=window).sum() / window
        vol = np.sqrt(estimator)
    else:
        estimator = (term1 + term2).mean()
        vol = np.sqrt(estimator)
    
    if annualize:
        vol = vol * np.sqrt(80 * 252)
    
    return vol

def calculate_intraday_volatility(data, window=80):
    """
    Calculate different intraday volatility measures from 5-minute data
    
    Parameters:
    - data: DataFrame with OHLC data
    - window: Window size for rolling calculations (default: 80 for one trading day)
    
    Returns:
    - DataFrame with different volatility measures
    """
    # Calculate returns
    returns = calculate_returns(data['close'])
    
    # Calculate different volatility measures
    volatility = pd.DataFrame(index=data.index)
    
    # Add realized volatility
    volatility['realized_vol'] = realized_volatility(returns, window=window)
    
    # Add Parkinson volatility
    volatility['parkinson_vol'] = parkinson_volatility(data['high'], data['low'], window=window)
    
    # Add Garman-Klass volatility
    volatility['garman_klass_vol'] = garman_klass_volatility(
        data['open'], data['high'], data['low'], data['close'], window=window
    )
    
    # Add Rogers-Satchell volatility
    volatility['rogers_satchell_vol'] = rogers_satchell_volatility(
        data['open'], data['high'], data['low'], data['close'], window=window
    )
    
    return volatility.dropna()

def plot_volatility(volatility, title="Intraday Volatility"):
    """Plot different volatility measures"""
    plt.figure(figsize=(12, 6))
    for col in volatility.columns:
        plt.plot(volatility.index, volatility[col], label=col)
    
    plt.title(title)
    plt.xlabel('Time')
    plt.ylabel('Annualized Volatility')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def main():
    # Example usage
    file_path = "frd_sample_index_SPX/SPX_5min_sample.csv"  # Replace with your data file
    
    try:
        # Load data
        data = load_intraday_data(file_path)
        
        # Calculate volatility with a rolling window of one trading day (80 five-minute intervals)
        volatility = calculate_intraday_volatility(data, window=80)
        
        # Print summary statistics
        print("Volatility Summary Statistics:")
        print(volatility.describe())
        
        # Plot volatility
        plot_volatility(volatility)
        
        # Save results if needed
        # volatility.to_csv("intraday_volatility_results.csv")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
