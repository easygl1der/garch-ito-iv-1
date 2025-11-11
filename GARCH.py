import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize

class GARCH:
    """
    GARCH(1,1) model implementation for volatility estimation
    
    The GARCH(1,1) model is defined as:
    σ²ₜ = ω + α·ε²ₜ₋₁ + β·σ²ₜ₋₁
    
    where:
    - σ²ₜ is conditional variance at time t
    - ω is constant term (omega)
    - α is ARCH parameter (impact of previous shock)
    - β is GARCH parameter (persistence of volatility)
    - ε²ₜ₋₁ is squared residual from previous period
    """
    
    def __init__(self, omega=0.1, alpha=0.1, beta=0.8):
        self.omega = omega  # constant term
        self.alpha = alpha  # ARCH parameter
        self.beta = beta    # GARCH parameter
        self.is_fitted = False
        self.params = None
        self.volatility = None
        self.residuals = None
        
    def _negative_log_likelihood(self, params, returns):
        """Calculate the negative log-likelihood function for GARCH(1,1) model"""
        omega, alpha, beta = params
        
        n = len(returns)
        h = np.zeros(n)  # conditional variance
        epsilon = returns  # residuals
        
        # Initialize the first variance value as sample variance
        h[0] = np.var(returns)
        
        # Calculate variance at each time point
        for t in range(1, n):
            h[t] = omega + alpha * epsilon[t-1]**2 + beta * h[t-1]
            
            # Ensure variance is positive
            if h[t] <= 0:
                return 1e10  # Return a large value to exclude invalid parameters
        
        # Log-likelihood function calculation
        log_likelihood = -0.5 * np.sum(np.log(h) + epsilon**2 / h)
        
        return -log_likelihood  # Return negative log-likelihood since we use minimize function
    
    def fit(self, returns, initial_params=None):
        """Fit the GARCH(1,1) model"""
        if initial_params is None:
            initial_params = [self.omega, self.alpha, self.beta]
        
        # Parameter bounds
        bounds = [
            (1e-6, 1),    # omega > 0
            (1e-6, 0.5),  # 0 < alpha < 0.5
            (0.5, 0.999)  # 0.5 < beta < 1 (ensure persistence)
        ]
        
        # Parameter constraints (alpha + beta < 1 ensures stationarity)
        constraints = ({'type': 'ineq', 'fun': lambda x: 1 - x[1] - x[2]})
        
        # Optimization
        optimization_result = minimize(
            self._negative_log_likelihood,
            initial_params,
            args=(returns,),
            bounds=bounds,
            constraints=constraints,
            method='SLSQP'
        )
        
        if optimization_result.success:
            self.params = optimization_result.x
            self.omega, self.alpha, self.beta = self.params
            
            # Calculate volatility after fitting
            self.calculate_volatility(returns)
            self.is_fitted = True
            print(f"Fitted parameters: omega={self.omega:.6f}, alpha={self.alpha:.6f}, beta={self.beta:.6f}")
            print(f"Log-likelihood value: {-optimization_result.fun:.6f}")
        else:
            print("Optimization failed:", optimization_result.message)
        
        return self
    
    def calculate_volatility(self, returns):
        """Calculate conditional volatility series"""
        n = len(returns)
        h = np.zeros(n)  # conditional variance
        
        # Set initial variance
        h[0] = np.var(returns)
        
        # Calculate variance series
        for t in range(1, n):
            h[t] = self.omega + self.alpha * returns[t-1]**2 + self.beta * h[t-1]
        
        self.volatility = np.sqrt(h)  # Convert to standard deviation
        self.residuals = returns
        
        return self.volatility
    
    def forecast(self, n_steps=1, last_return=None, last_variance=None):
        """Forecast volatility for n steps ahead"""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before forecasting")
        
        if last_return is None:
            last_return = self.residuals[-1]
        
        if last_variance is None:
            last_variance = self.volatility[-1]**2
        
        # Initialize forecast array
        forecasted_variance = np.zeros(n_steps)
        
        # First step forecast
        forecasted_variance[0] = self.omega + self.alpha * last_return**2 + self.beta * last_variance
        
        # Multi-step forecast
        for t in range(1, n_steps):
            forecasted_variance[t] = self.omega + (self.alpha + self.beta) * forecasted_variance[t-1]
        
        return np.sqrt(forecasted_variance) # 我们说的波动率是不带平方的


# Example usage
if __name__ == "__main__":
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Simulate 1000 days of return data
    n = 1000
    true_omega, true_alpha, true_beta = 0.01, 0.1, 0.85
    
    # Initialize arrays
    returns = np.zeros(n)
    sigma2 = np.zeros(n)
    
    # Set initial variance
    sigma2[0] = true_omega / (1 - true_alpha - true_beta)
    
    # # Generate GARCH process
    # for t in range(1, n):
    #     # Generate random shock
    #     z = np.random.normal(0, 1)
        
    #     # Calculate variance
    #     sigma2[t] = true_omega + true_alpha * returns[t-1]**2 + true_beta * sigma2[t-1]
        
    #     # Generate return
    #     returns[t] = z * np.sqrt(sigma2[t])
    
    # # Create and fit GARCH model
    # model = GARCH()
    # model.fit(returns)
    
    # # Calculate volatility
    # volatility = model.volatility
    
    # # Plot returns and volatility
    # plt.figure(figsize=(12, 8))
    
    # # Plot returns
    # plt.subplot(2, 1, 1)
    # plt.plot(returns, color='blue', alpha=0.7)
    # plt.title('Simulated Returns')
    # plt.ylabel('Return')
    # plt.grid(True)
    
    # # Plot volatility
    # plt.subplot(2, 1, 2)
    # plt.plot(volatility, color='red')
    # plt.title('GARCH(1,1) Volatility')
    # plt.xlabel('Time')
    # plt.ylabel('Volatility (σ)')
    # plt.grid(True)
    
    # plt.tight_layout()
    # plt.show()
    
    # # Forecast future volatility
    # forecast_steps = 20
    # forecasted_volatility = model.forecast(n_steps=forecast_steps)
    
    # print(f"\nForecasted volatility for the next {forecast_steps} periods:")
    # for i, vol in enumerate(forecasted_volatility):
    #     print(f"t+{i+1}: {vol:.6f}")
    
    # Real application example: Using actual stock data
    print("\nReal application example - Using stock data:")
    try:
        # Try to load example data, skip this part if unable to load
        # You can replace with your own data file path
        stock_data = pd.read_csv('^spx_d (1).csv')  # 替换为你的数据文件路径
        # Get Close prices and add the first day's Open price at the beginning
        # 获取收盘价数据
        close_prices = stock_data['Close'].values
        # 获取第一天的开盘价
        first_day_open = stock_data['Open'].values[0]
        # 将第一天的开盘价插入到收盘价序列的开头，形成完整的价格序列
        # 这样做是为了计算收益率时能够包含第一天的收益
        prices = np.insert(close_prices, 0, first_day_open)
        stock_returns = np.diff(np.log(prices)) * 100  # Calculate percentage log returns
        stock_dates = pd.to_datetime(stock_data['Date'])

        # 确保figures文件夹存在
        import os
        if not os.path.exists('figures'):
            os.makedirs('figures')

        stock_model = GARCH()
        stock_model.fit(stock_returns)
        print(f"Stock GARCH model parameters: omega={stock_model.omega:.6f}, alpha={stock_model.alpha:.6f}, beta={stock_model.beta:.6f}")
        print(f"Forecasted future volatility: {stock_model.forecast(n_steps=5)}")
        
        # 创建并保存第一张图：SPX Returns
        plt.figure(figsize=(12, 6))
        plt.plot(stock_dates, stock_returns, color='blue', alpha=0.7)
        plt.title(f'SPX Returns (2020-04-24 to 2025-04-23)')
        plt.xlabel('Date')
        plt.ylabel('Returns (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/SPX_Returns.png', dpi=300)
        plt.close()

        # 创建并保存第二张图：GARCH Volatility
        plt.figure(figsize=(12, 6))
        plt.plot(stock_dates, stock_model.volatility, color='red')
        plt.title(f'SPX GARCH(1,1) Volatility (2020-04-24 to 2025-04-23)')
        plt.xlabel('Date')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/GARCH_Volatility.png', dpi=300)
        plt.close()

        # 加载VIX数据
        vix_data = pd.read_csv('VIX_History.csv')
        vix_dates = pd.to_datetime(vix_data['Date'])
        vix_close = vix_data['Close'].values / np.sqrt(252)
        
        # 创建并保存第三张图：VIX Index
        plt.figure(figsize=(12, 6))
        plt.plot(vix_dates, vix_close, color='purple', linewidth=1.5)
        plt.title('VIX Index (2020-04-24 to 2025-04-23)')
        plt.xlabel('Date')
        plt.ylabel('VIX Index Value (×10$^{-2}$)')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/VIX_Index.png', dpi=300)
        plt.close()
        
        print(f"Successfully loaded and plotted VIX data with {len(vix_data)} data points")

        # 创建并保存第四张图：Comparison
        plt.figure(figsize=(12, 6))
        # Find common date range for both datasets
        common_start_date = max(stock_dates.min(), vix_dates.min())
        common_end_date = min(stock_dates.max(), vix_dates.max())
        
        # Filter data for common date range
        stock_mask = (stock_dates >= common_start_date) & (stock_dates <= common_end_date)
        vix_mask = (vix_dates >= common_start_date) & (vix_dates <= common_end_date)
        
        # Plot both volatility measures on the same graph
        plt.plot(stock_dates[stock_mask], stock_model.volatility[stock_mask], color='red', label='GARCH(1,1) Volatility')
        plt.plot(vix_dates[vix_mask], vix_close[vix_mask], color='purple', label='VIX Index (Annualized)')
        
        plt.title('Comparison of GARCH(1,1) Volatility and VIX Index')
        plt.xlabel('Date')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig('figures/GARCH_VIX_Comparison.png', dpi=300)
        plt.close()
        
        # 显示所有图表（可选）
        plt.figure(figsize=(12, 16))
        
        plt.subplot(4, 1, 1)
        plt.plot(stock_dates, stock_returns, color='blue', alpha=0.7)
        plt.title(f'SPX Returns (2020-04-24 to 2025-04-23)')
        plt.xlabel('Date')
        plt.ylabel('Returns (×10$^{-2}$)')
        plt.grid(True)

        plt.subplot(4, 1, 2)
        plt.plot(stock_dates, stock_model.volatility, color='red')
        plt.title(f'SPX GARCH(1,1) Volatility (2020-04-24 to 2025-04-23)')
        plt.xlabel('Date')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.grid(True)

        plt.subplot(4, 1, 3)
        plt.plot(vix_dates, vix_close, color='purple', linewidth=1.5)
        plt.title('VIX Index (2020-04-24 to 2025-04-23)')
        plt.xlabel('Date')
        plt.ylabel('VIX Index Value (×10$^{-2}$)')
        plt.grid(True)
        
        plt.subplot(4, 1, 4)
        plt.plot(stock_dates[stock_mask], stock_model.volatility[stock_mask], color='red', label='GARCH(1,1) Volatility')
        plt.plot(vix_dates[vix_mask], vix_close[vix_mask], color='purple', label='VIX Index (Annualized)')
        plt.title('Comparison of GARCH(1,1) Volatility and VIX Index')
        plt.xlabel('Date')
        plt.ylabel('Volatility (×10$^{-2}$)')
        plt.legend()
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig('figures/All_Plots_Combined.png', dpi=300)
        plt.show()

        # Calculate the aggregated volatility for the last 5 days over a 20-day trading period
        # Calculated by taking the square root of the sum of squared volatilities over the previous 20 trading days
        # σ̂₂₀ₐₗₗ = √∑ₜ₌₁²⁰ σ̂ₜ²
        
        # Get the last 5 days and their corresponding 20-day aggregated volatility
        last_5_days = stock_dates[-5:]
        aggregated_volatility = []
        
        for i in range(5):
            # Calculate the index for the current date and the starting index for the 20-day period
            current_idx = len(stock_model.volatility) - 5 + i
            start_idx = current_idx - 20
            
            # Ensure the index doesn't go out of bounds
            if start_idx < 0:
                start_idx = 0
                
            # Get the volatility data for the 20-day period
            vol_20d = stock_model.volatility[start_idx:current_idx]
            
            # Calculate the aggregated volatility: √∑σₜ²
            agg_vol = np.sqrt(np.sum(vol_20d**2))
            aggregated_volatility.append(agg_vol)
        
        # Print the results
        print("\n20-day Aggregated Volatility for the Last 5 Days:")
        for i, date in enumerate(last_5_days):
            print(f"{date.strftime('%Y-%m-%d')}: {aggregated_volatility[i]:.6f}")
        
    except:
        print("Unable to load example stock data. Please provide your own data file.")
