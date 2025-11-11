import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize
import warnings
import os
from datetime import datetime, timedelta
warnings.filterwarnings('ignore')

# Data preprocessing function 
def preprocess_data(returns_file, rv_file=None, simulate_rv=False):
    """
    Preprocess returns data and realized volatility data.
    If rv_file is None and simulate_rv is True, will simulate RV from returns.
    
    Args:
        returns_file: File with daily returns
        rv_file: File with realized volatility measures (optional)
        simulate_rv: If True and rv_file is None, simulate RV from returns
        
    Returns:
        DataFrame with dates, returns and RV
    """
    print("Loading and preprocessing data...")
    
    # Load returns data
    try:
        returns_data = pd.read_csv(returns_file)
    except Exception as e:
        print(f"Error loading returns data: {e}")
        raise
    
    print(f"Returns data loaded: {len(returns_data)} rows")
    
    # Convert dates to datetime
    returns_data['Date'] = pd.to_datetime(returns_data['Date'])
    returns_data.set_index('Date', inplace=True)
    
    # Calculate log returns if not provided
    if 'Returns' not in returns_data.columns:
        if 'Close' in returns_data.columns:
            returns_data['Returns'] = np.log(returns_data['Close']).diff() * 100
            returns_data = returns_data.dropna()
            print("Log returns calculated from Close prices")
    
    # Get RV data from file if provided
    if rv_file is not None:
        try:
            rv_data = pd.read_csv(rv_file)
            rv_data['Date'] = pd.to_datetime(rv_data['Date'])
            rv_data.set_index('Date', inplace=True)
            print(f"RV data loaded: {len(rv_data)} rows")
            
            # Merge returns and RV data
            data = pd.merge(returns_data[['Returns']], rv_data[['RV']], 
                            left_index=True, right_index=True, how='inner')
            
            print(f"Merged data: {len(data)} rows with both returns and RV")
        except Exception as e:
            print(f"Error loading RV data: {e}")
            simulate_rv = True
    
    # Simulate RV if no RV file or loading failed
    if rv_file is None or simulate_rv:
        print("Simulating Realized Volatility from daily data...")
        # Simulate RV using range-based volatility (Parkinson estimator) with adjustment
        if all(col in returns_data.columns for col in ['High', 'Low']):
            # Parkinson estimator: RV = 0.361 * log(High/Low)^2
            returns_data['RV'] = 0.361 * (np.log(returns_data['High']/returns_data['Low'])**2)
            # Apply a smaller smoothing window to reduce noise
            returns_data['RV'] = returns_data['RV'].rolling(window=3).mean().fillna(method='bfill')
            print("RV simulated using Parkinson (range-based) estimator with 3-day smoothing")
        else:
            # Use squared returns as a simple proxy for RV with less smoothing
            returns_data['RV'] = returns_data['Returns']**2
            returns_data['RV'] = returns_data['RV'].rolling(window=3).mean().fillna(method='bfill')
            print("RV simulated using squared returns with 3-day smoothing")
        
        data = returns_data[['Returns', 'RV']]
    
    # Reset index to get Date as column
    data = data.reset_index()
    
    # Remove any remaining missing values
    data = data.dropna()
    
    print(f"Final dataset: {len(data)} rows from {data['Date'].min().strftime('%Y-%m-%d')} to {data['Date'].max().strftime('%Y-%m-%d')}")
    
    return data

# Realized GARCH(RV) Model from Hansen, Huang & Shek (2012)
# 模型公式:
# r_t = σ_t * ε_t, ε_t ~ N(0,1)
# σ²_t = ω + γ * σ²_{t-1} + η * RV_{t-1}
# RV_t = a * σ²_{t+1} + b + u_t, u_t ~ N(0,σ²_u)
class RealizedGARCH:
    def __init__(self):
        self.params = None
        self.h = None
    
    def likelihood(self, params, returns, rv):
        """Log-likelihood function for Realized GARCH(RV) model."""
        omega, gamma, eta, a, b, sigma_u = params
        
        T = len(returns)
        h = np.zeros(T+1)  # +1 for h_{n+1} in RV equation
        rv_hat = np.zeros(T)
        
        # Initialize conditional variance
        h[0] = np.var(returns)
        
        # Joint log-likelihood of returns and RV
        llh_r = 0
        llh_rv = 0
        
        for t in range(T):
            if t > 0:
                # Volatility equation
                h[t] = omega + gamma * h[t-1]
                if t-1 < len(rv):
                    h[t] += eta * rv[t-1]
            
            # Ensure positive variance
            if h[t] <= 0:
                h[t] = 0.00001
            
            # Log-likelihood for returns
            llh_r += -0.5 * (np.log(h[t]) + returns[t]**2 / h[t])
            
            # Forecast h[t+1] for the measurement equation
            if t < T-1:
                h[t+1] = omega + gamma * h[t]
                if t < len(rv):
                    h[t+1] += eta * rv[t]
            else:
                # For the last observation, use the same approach
                h[t+1] = omega + gamma * h[t]
                if t < len(rv):
                    h[t+1] += eta * rv[t]
            
            # RV measurement equation
            if t < len(rv):
                rv_hat[t] = a * h[t+1] + b
                llh_rv += -0.5 * (np.log(2*np.pi*sigma_u**2) + 
                                 (rv[t] - rv_hat[t])**2 / sigma_u**2)
        
        # Total log-likelihood
        llh = llh_r + llh_rv
        
        return -llh  # Minimize negative log-likelihood
    
    def fit(self, returns, rv, initial_params=None):
        """Fit the Realized GARCH(RV) model."""
        if initial_params is None:
            # [omega, gamma, eta, a, b, sigma_u] - Adjusted initial values for better optimization
            initial_params = [0.005, 0.7, 0.2, 0.8, 0.01, 0.05]
        
        # Parameter bounds - Relaxed bounds for better exploration
        bounds = [
            (1e-6, 2),      # omega > 0
            (0, 0.9),       # 0 <= gamma < 0.9
            (0, 0.9),       # 0 <= eta < 0.9
            (0.1, 5),       # a > 0
            (-2, 2),        # b (can be positive or negative)
            (1e-6, 2)       # sigma_u > 0
        ]
        
        # Stationarity constraint: gamma + eta < 1
        constraints = ({'type': 'ineq', 'fun': lambda x: 1 - x[1] - x[2]})
        
        # Optimize log-likelihood function with increased iterations
        result = minimize(
            self.likelihood,
            initial_params,
            args=(returns, rv),
            bounds=bounds,
            constraints=constraints,
            method='SLSQP',
            options={'maxiter': 5000, 'ftol': 1e-8}
        )
        
        self.params = result.x
        self.omega, self.gamma, self.eta, self.a, self.b, self.sigma_u = self.params
        
        print("\nRealized GARCH(RV) Model Parameters:")
        print(f"omega:   {self.omega:.6f}")
        print(f"gamma:   {self.gamma:.6f}")
        print(f"eta:     {self.eta:.6f}")
        print(f"a:       {self.a:.6f}")
        print(f"b:       {self.b:.6f}")
        print(f"sigma_u: {self.sigma_u:.6f}")
        print(f"Persistence (gamma + eta): {self.gamma + self.eta:.6f}")
        
        # Calculate in-sample volatility
        self.h = self.volatility(returns, rv)
        
        return self
    
    def volatility(self, returns, rv):
        """Calculate in-sample volatility."""
        if self.params is None:
            raise Exception("Model must be fit before calculating volatility")
            
        omega, gamma, eta, a, b, sigma_u = self.params
        
        T = len(returns)
        h = np.zeros(T+1)  # +1 for h_{n+1}
        
        # Initialize conditional variance
        h[0] = np.var(returns)
        
        # Calculate conditional variance
        for t in range(1, T):
            h[t] = omega + gamma * h[t-1]
            if t-1 < len(rv):
                h[t] += eta * rv[t-1]
            
            # Ensure positive variance
            if h[t] <= 0:
                h[t] = 0.00001
        
        # Calculate h[T+1] for completeness
        h[T] = omega + gamma * h[T-1]
        if T-1 < len(rv):
            h[T] += eta * rv[T-1]
        
        return np.sqrt(h)  # Return volatility (standard deviation)
    
    def forecast(self, returns, rv, steps=1):
        """Forecast volatility for steps ahead."""
        if self.params is None:
            raise Exception("Model must be fit before forecasting")
            
        omega, gamma, eta, a, b, sigma_u = self.params
        
        T = len(returns)
        h = np.zeros(T + steps)
        rv_hat = np.zeros(T)
        
        # Initialize conditional variance
        h[0] = np.var(returns)
        
        # Calculate in-sample conditional variance
        for t in range(1, T):
            h[t] = omega + gamma * h[t-1]
            if t-1 < len(rv):
                h[t] += eta * rv[t-1]
            
            # Ensure positive variance
            if h[t] <= 0:
                h[t] = 0.00001
                
            # Calculate fitted RV
            if t < T:
                rv_hat[t] = a * h[t+1] + b
        
        # Forecast future conditional variance
        for t in range(T, T + steps):
            if t-1 < len(rv):
                rv_term = eta * rv[t-1]
            else:
                # If we don't have future RV, use the measurement equation to predict it
                if t-1 < len(rv_hat):
                    rv_term = eta * rv_hat[t-1]
                else:
                    rv_term = eta * (a * h[t-1] + b)  # Use model-implied RV
            
            h[t] = omega + gamma * h[t-1] + rv_term
            
            # Ensure positive variance
            if h[t] <= 0:
                h[t] = 0.00001
        
        return np.sqrt(h), rv_hat  # Return volatility (standard deviation) and fitted RV

# Function to simulate high-frequency returns and compute realized volatility
def simulate_high_frequency_data(n_days=500, n_intraday=100, mu=0, sigma=0.2, alpha=0.85):
    """
    Simulate high-frequency returns with GARCH-like volatility dynamics.
    
    Args:
        n_days: Number of days to simulate
        n_intraday: Number of intraday returns per day
        mu: Mean of returns
        sigma: Base volatility level
        alpha: Persistence of volatility
        
    Returns:
        A DataFrame with daily returns and realized volatility
    """
    print(f"Simulating {n_days} days of high-frequency data with {n_intraday} observations per day...")
    
    # Generate daily volatility process (simplified GARCH-like process)
    daily_vol = np.zeros(n_days)
    daily_vol[0] = sigma
    
    for t in range(1, n_days):
        daily_vol[t] = np.sqrt(0.05 + alpha * daily_vol[t-1]**2 + 0.1 * np.random.normal(0, 0.05)**2)
    
    # Generate high-frequency returns and compute RV
    daily_returns = np.zeros(n_days)
    realized_vol = np.zeros(n_days)
    
    for day in range(n_days):
        # Intraday vol is daily vol with some intraday pattern
        intraday_vol = daily_vol[day] * (1 + 0.2 * np.sin(np.linspace(0, np.pi, n_intraday)))
        
        # Generate high-frequency returns
        hf_returns = np.random.normal(mu/n_intraday, intraday_vol, n_intraday)
        
        # Compute daily return as sum of intraday returns
        daily_returns[day] = np.sum(hf_returns)
        
        # Compute realized volatility (annualized)
        realized_vol[day] = np.sqrt(np.sum(hf_returns**2))
    
    # Create dates for the simulation
    start_date = datetime(2020, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(n_days)]
    
    # Create DataFrame with simulated data
    data = pd.DataFrame({
        'Date': dates,
        'Returns': daily_returns,
        'RV': realized_vol
    })
    
    return data

# Example usage
if __name__ == "__main__":
    # Ensure figures folder exists
    if not os.path.exists('figures'):
        os.makedirs('figures')
    
    # Use SPX data if available, otherwise simulate data
    try:
        # Try to use real data first
        data = preprocess_data('^spx_d (1).csv', simulate_rv=True)
        dates = data['Date']
        returns = data['Returns'].values
        rv = data['RV'].values
        
        print(f"Using real SPX data with simulated RV")
        is_simulated = False
    except Exception as e:
        print(f"Could not load real data: {e}")
        print("Using simulated high-frequency data instead")
        
        # Simulate data with high-frequency observations for RV
        data = simulate_high_frequency_data(n_days=1000, n_intraday=78)
        dates = data['Date']
        returns = data['Returns'].values
        rv = data['RV'].values
        is_simulated = True
    
    # Fit Realized GARCH(RV) model
    print("\nFitting Realized GARCH(RV) model...")
    model = RealizedGARCH()
    model.fit(returns, rv)
    
    # Forecast volatility
    h, rv_hat = model.forecast(returns, rv, steps=10)
    print(f"Forecasted volatility (next 10 days): {h[-10:]}")
    
    # Plot results
    plt.figure(figsize=(12, 8))
    
    # Plot 1: Returns
    plt.subplot(3, 1, 1)
    plt.plot(dates, returns, 'b', alpha=0.7)
    plt.title('Returns' + (' (Simulated)' if is_simulated else ''))
    plt.ylabel('Returns (×10$^{-2}$)')
    plt.grid(True)
    
    # Plot 2: Realized Volatility
    plt.subplot(3, 1, 2)
    plt.plot(dates, rv, 'orange', alpha=0.7, label='Realized Volatility')
    plt.plot(dates, rv_hat, 'r--', alpha=0.7, label='Fitted RV')
    plt.title('Realized Volatility' + (' (Simulated)' if is_simulated else ''))
    plt.ylabel('RV (×10$^{-2}$)')
    plt.legend()
    plt.grid(True)
    
    # Plot 3: Model Volatility
    plt.subplot(3, 1, 3)
    plt.plot(dates, h[1:len(returns)+1], 'g', label='Realized GARCH Volatility')
    plt.plot(dates, rv, 'orange', alpha=0.5, label='Realized Volatility')
    plt.title('Realized GARCH(RV) Model Volatility')
    plt.xlabel('Date')
    plt.ylabel('Volatility (×10$^{-2}$)')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('figures/Realized_GARCH_RV.png', dpi=300)
    
    # Plot forecasts for the last 100 days
    if len(dates) > 100:
        forecast_days = 100
        plt.figure(figsize=(12, 6))
        forecast_start = len(dates) - forecast_days
        
        plt.plot(dates[forecast_start:], h[forecast_start+1:len(returns)+1], 'g', label='Volatility')
        plt.plot(dates[forecast_start:], rv[forecast_start:], 'orange', alpha=0.5, label='RV')
        
        # Add out-of-sample forecasts
        forecast_dates = [dates.iloc[-1] + timedelta(days=i) for i in range(1, 11)]
        plt.plot(forecast_dates, h[-10:], 'r--', label='Forecast')
        
        plt.title('Realized GARCH(RV) Volatility Forecast')
        plt.xlabel('Date')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.legend()
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig('figures/Realized_GARCH_RV_Forecast.png', dpi=300)
    
    # Calculate 20-day aggregated volatility
    if len(h) > 20:
        # Calculate 20-day aggregated volatility for each day
        h_squared = h**2  # Square the volatilities
        h_20d = np.zeros(len(h) - 20)
        
        for i in range(len(h) - 20):
            # Sum of squared volatilities over 20 days, then take square root
            h_20d[i] = np.sqrt(np.sum(h_squared[i+1:i+21]))
        
        # Create dates for the 20-day aggregated volatility
        # Ensure dates_20d and h_20d have the same length
        dates_20d = dates[19:len(h)-1].reset_index(drop=True)
        
        # Print the last 5 days of 20-day aggregated volatility
        print("\n20-day Aggregated Volatility for the last 5 days:")
        for i in range(1, 6):
            if len(h_20d) >= i:
                print(f"{dates_20d.iloc[-i].strftime('%Y-%m-%d')}: {h_20d[-i]:.6f}")
        
        # # Plot 20-day aggregated volatility
        # plt.figure(figsize=(12, 6))
        # plt.plot(dates_20d, h_20d, 'b', label='Realized GARCH(RV) 20-day Aggregated Volatility')
        # plt.title('20-day Aggregated Volatility')
        # plt.xlabel('Date')
        # plt.ylabel('Volatility')
        # plt.legend()
        # plt.grid(True)
        # plt.tight_layout()
        # plt.savefig('figures/Realized_GARCH_RV_20d_Aggregated.png', dpi=300)
    
    plt.show()
