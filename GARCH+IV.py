import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize
import warnings
import os
from datetime import datetime, timedelta
warnings.filterwarnings('ignore')

# Data preprocessing function to handle missing data
def preprocess_data(spx_file, vix_file):
    """
    Preprocess SPX and VIX data files and handle missing data.
    Returns aligned dataframes with filled missing values.
    """
    print("Loading and preprocessing data...")
    
    # Load data files
    try:
        spx_data = pd.read_csv(spx_file)
        vix_data = pd.read_csv(vix_file)
    except Exception as e:
        print(f"Error loading data files: {e}")
        raise
    
    print(f"Raw data loaded - SPX: {len(spx_data)} rows, VIX: {len(vix_data)} rows")
    
    # Convert dates to datetime
    spx_data['Date'] = pd.to_datetime(spx_data['Date'])
    vix_data['Date'] = pd.to_datetime(vix_data['Date'])
    
    # Set Date as index for easier manipulation
    spx_data.set_index('Date', inplace=True)
    vix_data.set_index('Date', inplace=True)
    
    # Identify the common date range
    start_date = max(spx_data.index.min(), vix_data.index.min())
    end_date = min(spx_data.index.max(), vix_data.index.max())
    
    print(f"Common date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    # Create a complete date range (only business days)
    date_range = pd.date_range(start=start_date, end=end_date, freq='B')
    
    # Reindex data with the complete date range
    spx_reindexed = spx_data.reindex(date_range)
    vix_reindexed = vix_data.reindex(date_range)
    
    # Check for missing data
    spx_missing = spx_reindexed['Close'].isna().sum()
    vix_missing = vix_reindexed['Close'].isna().sum()
    
    if spx_missing > 0 or vix_missing > 0:
        print(f"Found missing data: SPX ({spx_missing} rows), VIX ({vix_missing} rows)")
        
        # Fill missing values using linear interpolation for gaps
        # Use forward/backward fill for edges if needed
        spx_reindexed = spx_reindexed.interpolate(method='linear').fillna(method='ffill').fillna(method='bfill')
        vix_reindexed = vix_reindexed.interpolate(method='linear').fillna(method='ffill').fillna(method='bfill')
        
        print("Missing data has been filled.")
    else:
        print("No missing data found.")
    
    # Calculate returns for SPX (using log returns)
    log_returns = np.log(spx_reindexed['Close']).diff() * 100
    
    # First element will be NaN, replace with 0 or drop
    log_returns = log_returns.dropna()
    
    # Get corresponding dates for returns (one less than original data)
    return_dates = log_returns.index
    
    # Filter VIX data to match return dates
    vix_filtered = vix_reindexed.loc[return_dates]
    
    # Convert VIX to daily volatility
    vix_daily = vix_filtered['Close'] / np.sqrt(252)
    
    # Double-check lengths are the same
    if len(log_returns) != len(vix_daily):
        print(f"WARNING: Length mismatch after filtering: returns ({len(log_returns)}), VIX ({len(vix_daily)})")
        # Ensure we use only common dates
        common_dates = return_dates.intersection(vix_daily.index)
        log_returns = log_returns.loc[common_dates]
        vix_daily = vix_daily.loc[common_dates]
        print(f"Adjusted to common dates: {len(common_dates)} rows")
    
    # Create final dataframe with processed data
    data = pd.DataFrame({
        'Date': log_returns.index,
        'Returns': log_returns.values,
        'VIX_Daily': vix_daily.values
    })
    
    print(f"Data preprocessing completed. Final dataset has {len(data)} rows.")
    
    return data

# GARCH+IV Model based on Koopman, Jungbacker & Hol (2005)
# 模型公式:
# r_t = σ_t * ε_t, ε_t ~ N(0,1)
# σ²_t = ω + γ * σ²_{t-1} + β * r²_{t-1} + η * IV²_{t-1}
class GARCHIV:
    def __init__(self):
        self.params = None
        self.h = None
        
    def likelihood(self, params, returns, iv):
        """Log-likelihood function for GARCH+IV model."""
        omega, gamma, beta, eta = params
        
        T = len(returns)
        h = np.zeros(T)
        
        # Initialize conditional variance
        h[0] = np.var(returns)
        
        # Recursively calculate conditional variance
        for t in range(1, T):
            if t-1 < len(iv):
                iv_term = eta * iv[t-1]**2
            else:
                iv_term = 0
                
            h[t] = omega + gamma * h[t-1] + beta * returns[t-1]**2 + iv_term
            
            # Ensure positive variance
            if h[t] <= 0:
                h[t] = 0.00001
        
        # Log-likelihood: L = -0.5 * Σ(log(σ²_t) + r²_t/σ²_t)
        llh = -0.5 * np.sum(np.log(h) + returns**2 / h)
        
        return -llh  # Minimize negative log-likelihood
    
    def fit(self, returns, iv, initial_params=None):
        """Fit the GARCH+IV model."""
        if initial_params is None:
            # [omega, gamma, beta, eta] - Adjusted initial values for better optimization
            initial_params = [0.005, 0.7, 0.15, 0.15]
        
        # Parameter bounds - Relaxed bounds for better exploration
        bounds = [
            (1e-6, 2),      # omega > 0
            (0, 0.9),       # 0 <= gamma < 0.9
            (0, 0.9),       # 0 <= beta < 0.9
            (0, 0.9)        # 0 <= eta < 0.9
        ]
        
        # GARCH stationarity constraint: gamma + beta < 1
        constraints = ({'type': 'ineq', 'fun': lambda x: 1 - x[1] - x[2]})
        
        # Optimize log-likelihood function with increased iterations
        result = minimize(
            self.likelihood,
            initial_params,
            args=(returns, iv),
            bounds=bounds,
            constraints=constraints,
            method='SLSQP',
            options={'maxiter': 5000, 'ftol': 1e-8}
        )
        
        self.params = result.x
        self.omega, self.gamma, self.beta, self.eta = self.params
        print(f"GARCH+IV Model Parameters:")
        print(f"omega: {self.omega:.6f}")
        print(f"gamma: {self.gamma:.6f}")
        print(f"beta:  {self.beta:.6f}")
        print(f"eta:   {self.eta:.6f}")
        print(f"Persistence (gamma + beta): {self.gamma + self.beta:.6f}")
        
        return self
    
    def forecast(self, returns, iv, steps=1):
        """Forecast volatility for steps ahead."""
        if self.params is None:
            raise Exception("Model must be fit before forecasting")
            
        omega, gamma, beta, eta = self.params
        
        T = len(returns)
        h = np.zeros(T + steps)
        
        # Initialize conditional variance
        h[0] = np.var(returns)
        
        # Calculate in-sample conditional variance
        for t in range(1, T):
            if t-1 < len(iv):
                iv_term = eta * iv[t-1]**2
            else:
                iv_term = 0
                
            h[t] = omega + gamma * h[t-1] + beta * returns[t-1]**2 + iv_term
        
        # Forecast future conditional variance
        for t in range(T, T + steps):
            if t-1 < len(iv):
                iv_term = eta * iv[t-1]**2
            else:
                iv_term = 0
                
            h[t] = omega + gamma * h[t-1] + beta * returns[t-1]**2 + iv_term
        
        return np.sqrt(h)  # Return volatility (standard deviation)


# Realized GARCH(IV) Model based on Hansen, Huang & Shek (2012)
# 模型公式:
# r_t = σ_t * ε_t, ε_t ~ N(0,1)
# σ²_t = ω + γ * σ²_{t-1} + η * IV²_{t-1}
# IV²_t = a * σ²_{t+1} + b + u_t, u_t ~ N(0,σ²_u)
class RealizedGARCHIV:
    def __init__(self):
        self.params = None
        self.h = None
        
    def likelihood(self, params, returns, iv):
        """Log-likelihood function for Realized GARCH(IV) model."""
        omega, gamma, eta, a, b, sigma_u = params
        
        T = len(returns)
        h = np.zeros(T+1)  # +1 for h_{n+1} in IV equation
        iv_hat = np.zeros(T)
        
        # Initialize conditional variance
        h[0] = np.var(returns)
        
        # Joint log-likelihood of returns and IV
        llh_r = 0
        llh_iv = 0
        
        for t in range(T):
            if t > 0:
                h[t] = omega + gamma * h[t-1]
                if t-1 < len(iv):
                    h[t] += eta * iv[t-1]**2
            
            # Ensure positive variance
            if h[t] <= 0:
                h[t] = 0.00001
            
            # Log-likelihood for returns: L_r = -0.5 * Σ(log(σ²_t) + r²_t/σ²_t)
            llh_r += -0.5 * (np.log(h[t]) + returns[t]**2 / h[t])
            
            # Forecast h[t+1] for the measurement equation
            if t < T-1:
                h[t+1] = omega + gamma * h[t]
                if t < len(iv):
                    h[t+1] += eta * iv[t]**2
            else:
                # For the last observation, use the same approach
                h[t+1] = omega + gamma * h[t]
                if t < len(iv):
                    h[t+1] += eta * iv[t]**2
            
            # IV measurement equation: IV²_t = a * σ²_{t+1} + b + u_t
            if t < len(iv):
                iv_hat[t] = np.sqrt(a * h[t+1] + b)
                # Log-likelihood for IV: L_IV = -0.5 * Σ(log(2πσ²_u) + (IV²_t - IV²_hat)²/σ²_u)
                llh_iv += -0.5 * (np.log(2*np.pi*sigma_u**2) + 
                                 (iv[t]**2 - iv_hat[t]**2)**2 / sigma_u**2)
        
        # Total log-likelihood: L = L_r + L_IV
        llh = llh_r + llh_iv
        
        return -llh  # Minimize negative log-likelihood
    
    def fit(self, returns, iv, initial_params=None):
        """Fit the Realized GARCH(IV) model."""
        if initial_params is None:
            # [omega, gamma, eta, a, b, sigma_u]
            initial_params = [0.01, 0.8, 0.1, 1.0, 0.0, 0.1]
        
        # Parameter bounds
        bounds = [
            (1e-6, 1),      # omega > 0
            (0, 0.999),     # 0 <= gamma < 1
            (0, 0.999),     # 0 <= eta < 1
            (0.1, 10),      # a > 0
            (-1, 1),        # b (can be positive or negative)
            (1e-6, 1)       # sigma_u > 0
        ]
        
        # Stationarity constraint: gamma + eta < 1
        constraints = ({'type': 'ineq', 'fun': lambda x: 1 - x[1] - x[2]})
        
        # Optimize log-likelihood function
        result = minimize(
            self.likelihood,
            initial_params,
            args=(returns, iv),
            bounds=bounds,
            constraints=constraints,
            method='SLSQP'
        )
        
        self.params = result.x
        self.omega, self.gamma, self.eta, self.a, self.b, self.sigma_u = self.params
        print("\nRealized GARCH(IV) Model Parameters:")
        print(f"omega:  {self.omega:.6f}")
        print(f"gamma:  {self.gamma:.6f}")
        print(f"eta:    {self.eta:.6f}")
        print(f"a:      {self.a:.6f}")
        print(f"b:      {self.b:.6f}")
        print(f"sigma_u: {self.sigma_u:.6f}")
        print(f"Persistence (gamma + eta): {self.gamma + self.eta:.6f}")
        
        return self
    
    def forecast(self, returns, iv, steps=1):
        """Forecast volatility for steps ahead."""
        if self.params is None:
            raise Exception("Model must be fit before forecasting")
            
        omega, gamma, eta, a, b, sigma_u = self.params
        
        T = len(returns)
        h = np.zeros(T + steps)
        iv_hat = np.zeros(T)
        
        # Initialize conditional variance
        h[0] = np.var(returns)
        
        # Calculate in-sample conditional variance
        for t in range(1, T):
            if t-1 < len(iv):
                iv_term = eta * iv[t-1]**2
            else:
                iv_term = 0
                
            h[t] = omega + gamma * h[t-1] + iv_term
            
            if t < len(iv):
                iv_hat[t] = np.sqrt(a * h[t+1] + b)
        
        # Forecast future conditional variance
        for t in range(T, T + steps):
            if t-1 < len(iv):
                iv_term = eta * iv[t-1]**2
            else:
                iv_term = 0
                
            h[t] = omega + gamma * h[t-1] + iv_term
        
        return np.sqrt(h), iv_hat


# 计算20天聚合波动率
def calculate_20d_aggregated_volatility(volatility):
    """
    计算20天聚合波动率
    σ_{20d, aggregated} = sqrt(sum(σ_t^2 for t in range(1,21)))
    """
    aggregated_vol = []
    for i in range(20, len(volatility)):
        # 计算前20天波动率的平方和再开根号
        vol_20d = np.sqrt(np.sum(volatility[i-20:i]**2))
        aggregated_vol.append(vol_20d)
    return np.array(aggregated_vol)


# Example usage
if __name__ == "__main__":
    # Ensure figures folder exists
    if not os.path.exists('figures'):
        os.makedirs('figures')
    
    try:
        # Preprocess data with missing data handling
        processed_data = preprocess_data('^spx_d (1).csv', 'VIX_History.csv')
        
        # Extract data for modeling
        dates = processed_data['Date']
        returns = processed_data['Returns']
        implied_vol = processed_data['VIX_Daily']
        
        print(f"Model data ready: {len(dates)} trading days from {dates.min().strftime('%Y-%m-%d')} to {dates.max().strftime('%Y-%m-%d')}")
        
        # Fit GARCH+IV model
        print("\nFitting GARCH+IV model...")
        model1 = GARCHIV()
        model1.fit(returns.values, implied_vol.values)
        
        # Forecast volatility
        h1 = model1.forecast(returns.values, implied_vol.values)
        print(f"Forecasted future volatility (GARCH+IV, next 5 days): {h1[-5:]}")
        
        # Fit Realized GARCH(IV) model
        print("\nFitting Realized GARCH(IV) model...")
        model2 = RealizedGARCHIV()
        model2.fit(returns.values, implied_vol.values)
        
        # Forecast volatility
        h2, iv_hat = model2.forecast(returns.values, implied_vol.values)
        print(f"Forecasted future volatility (Realized GARCH(IV), next 5 days): {h2[-5:]}")
        
        # 计算20天聚合波动率
        h1_20d = calculate_20d_aggregated_volatility(h1[1:len(returns)+1])
        h2_20d = calculate_20d_aggregated_volatility(h2[1:len(returns)+1])
        
        # 获取对应的日期（从第20天开始）
        dates_20d = dates[20:]
        
        # 输出倒数100天的近20个交易日内的平均波动率
        last_100_days = min(100, len(h1_20d))
        print("\n倒数100天的近20个交易日内的平均波动率:")
        print("\nGARCH+IV模型:")
        for i in range(last_100_days):
            idx = len(h1_20d) - last_100_days + i
            print(f"{dates_20d.iloc[idx].strftime('%Y-%m-%d')}: {h1_20d[idx]:.6f}")
        
        print("\nRealized GARCH(IV)模型:")
        for i in range(last_100_days):
            idx = len(h2_20d) - last_100_days + i
            print(f"{dates_20d.iloc[idx].strftime('%Y-%m-%d')}: {h2_20d[idx]:.6f}")
        
        # Plot results
        
        # Plot 1: Returns
        plt.figure(figsize=(12, 6))
        plt.plot(dates, returns, color='blue', alpha=0.7)
        plt.title('SPX Returns')
        plt.xlabel('Date')
        plt.ylabel('Returns (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/SPX_Returns_GARCHIV.png', dpi=300)
        plt.close()
        
        # Plot 2: Implied Volatility (VIX)
        plt.figure(figsize=(12, 6))
        plt.plot(dates, implied_vol, color='purple', linewidth=1.5)
        plt.title('VIX Index (Daily)')
        plt.xlabel('Date')
        plt.ylabel('VIX Index Value (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/VIX_Daily_GARCHIV.png', dpi=300)
        plt.close()
        
        # Plot 3: GARCH+IV volatility forecast
        plt.figure(figsize=(12, 6))
        plt.plot(dates, h1[1:len(returns)+1], 'g', label='GARCH+IV Volatility')
        plt.plot(dates, implied_vol, 'r', alpha=0.5, label='Implied Volatility (VIX)')
        plt.legend()
        plt.title('GARCH+IV Model Volatility Forecast')
        plt.xlabel('Date')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/GARCHIV_Volatility.png', dpi=300)
        plt.close()
        
        # Plot 4: Realized GARCH(IV) volatility forecast
        plt.figure(figsize=(12, 6))
        plt.plot(dates, h2[1:len(returns)+1], 'c', label='Realized GARCH(IV) Volatility')
        plt.plot(dates, implied_vol, 'r', alpha=0.5, label='Implied Volatility (VIX)')
        plt.legend()
        plt.title('Realized GARCH(IV) Model Volatility Forecast')
        plt.xlabel('Date')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/Realized_GARCHIV_Volatility.png', dpi=300)
        plt.close()
        
        # Plot 5: Comparison of all volatility measures
        plt.figure(figsize=(12, 8))
        plt.plot(dates, h1[1:len(returns)+1], 'g', label='GARCH+IV Volatility')
        plt.plot(dates, h2[1:len(returns)+1], 'c', label='Realized GARCH(IV) Volatility')
        plt.plot(dates, implied_vol, 'r', alpha=0.5, label='Implied Volatility (VIX)')
        plt.legend()
        plt.title('Comparison of Volatility Models')
        plt.xlabel('Date')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/Volatility_Models_Comparison.png', dpi=300)
        plt.close()
        
        # Plot 6: 20-day Aggregated Volatility
        plt.figure(figsize=(12, 6))
        plt.plot(dates_20d, h1_20d, 'g', label='GARCH+IV 20-day Aggregated Volatility')
        plt.plot(dates_20d, h2_20d, 'c', label='Realized GARCH(IV) 20-day Aggregated Volatility')
        plt.legend()
        plt.title('20-day Aggregated Volatility')
        plt.xlabel('Date')
        plt.ylabel('Aggregated Volatility (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/20day_Aggregated_Volatility.png', dpi=300)
        plt.close()
        
        # Combined plot - Split into two figures

        # Figure 1: Returns and VIX
        plt.figure(figsize=(12, 8)) # Adjust figsize for 2 plots

        plt.subplot(2, 1, 1)
        plt.plot(dates, returns, color='blue', alpha=0.7)
        plt.title('SPX Returns')
        plt.ylabel('Returns (×10$^{-2}$)')
        plt.grid(True)

        plt.subplot(2, 1, 2)
        plt.plot(dates, implied_vol, color='purple', linewidth=1.5)
        plt.title('VIX Index (Daily)')
        plt.xlabel('Date') # Only add xlabel to the bottom plot
        plt.ylabel('VIX (×10$^{-2}$)')
        plt.grid(True)

        plt.tight_layout()
        plt.savefig('figures/GARCHIV_Plots_Part1.png', dpi=300)
        plt.close() # Close the first figure

        # Figure 2: GARCH+IV and Realized GARCH(IV) Volatility
        plt.figure(figsize=(12, 8)) # Adjust figsize for 2 plots

        plt.subplot(2, 1, 1)
        plt.plot(dates, h1[1:len(returns)+1], 'g', label='GARCH+IV Volatility')
        plt.plot(dates, implied_vol, 'r', alpha=0.5, label='Implied Volatility (VIX)')
        plt.title('GARCH+IV Model Volatility')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.legend()
        plt.grid(True)

        plt.subplot(2, 1, 2)
        plt.plot(dates, h2[1:len(returns)+1], 'c', label='Realized GARCH(IV) Volatility')
        plt.plot(dates, implied_vol, 'r', alpha=0.5, label='Implied Volatility (VIX)')
        plt.title('Realized GARCH(IV) Model Volatility')
        plt.xlabel('Date') # Only add xlabel to the bottom plot
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.legend()
        plt.grid(True)

        plt.tight_layout()
        plt.savefig('figures/GARCHIV_Plots_Part2.png', dpi=300)
        # No need to call plt.show() if just saving
        # plt.show()
        plt.close() # Close the second figure
    
    except Exception as e:
        print(f"Error: {e}")
        print("Unable to process data or fit models. Please check your data files.")
