import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Import model classes from existing files
# We'll use dynamic imports in the main section to handle file naming

def calculate_20d_aggregated_volatility(volatility):
    """
    Calculate 20-day aggregated volatility
    σ_{20d, aggregated} = sqrt(sum(σ_t^2 for t in range(1,21)))
    """
    aggregated_vol = []
    for i in range(20, len(volatility)):
        # Calculate square root of sum of squared volatilities over the previous 20 days
        vol_20d = np.sqrt(np.sum(volatility[i-20:i]**2))
        aggregated_vol.append(vol_20d)
    return np.array(aggregated_vol)

# 创建一个安全保存函数，处理文件被占用的情况
def safe_to_csv(df, filepath, index=False):
    """安全地将DataFrame保存为CSV文件，如果文件被占用则尝试使用备用名称"""
    try:
        df.to_csv(filepath, index=index)
        return filepath, True
    except PermissionError:
        # 文件可能被占用，尝试使用带时间戳的文件名
        directory = os.path.dirname(filepath)
        filename = os.path.basename(filepath)
        name, ext = os.path.splitext(filename)
        timestamp = datetime.now().strftime("%H%M%S")
        new_filepath = os.path.join(directory, f"{name}_{timestamp}{ext}")
        
        try:
            df.to_csv(new_filepath, index=index)
            print(f"原文件被占用，已保存至备用文件: {new_filepath}")
            return new_filepath, True
        except Exception as e:
            print(f"保存文件时出错: {e}")
            # 尝试保存在当前目录
            current_filepath = f"{name}_{timestamp}{ext}"
            try:
                df.to_csv(current_filepath, index=index)
                print(f"已保存到当前目录: {current_filepath}")
                return current_filepath, True
            except Exception as e2:
                print(f"无法保存文件: {e2}")
                return None, False

def run_and_export_models(GARCH, GARCHIV, RealizedGARCHIV, RealizedGARCH, preprocess_data):
    print("Running all volatility models and exporting results...")
    
    # Ensure output directory exists
    if not os.path.exists('output'):
        try:
            os.makedirs('output')
        except Exception as e:
            print(f"Error creating output directory: {e}")
            print("Will attempt to save files in current directory instead")
            output_dir = ""
    else:
        output_dir = "output/"
    
    try:
        # Load SPX data
        spx_file = '^spx_d (1).csv'
        vix_file = 'VIX_History.csv'
        rv_file = 'SPX.GI-波动率统计-20250425.csv'
        
        # Load and preprocess data for GARCH model
        stock_data = pd.read_csv(spx_file)
        stock_dates = pd.to_datetime(stock_data['Date'])
        
        # Get Close prices and calculate returns
        close_prices = stock_data['Close'].values
        first_day_open = stock_data['Open'].values[0]
        prices = np.insert(close_prices, 0, first_day_open)
        stock_returns = np.diff(np.log(prices)) * 100  # Calculate percentage log returns
        
        # Load real realized volatility data
        print("\nLoading realized volatility data...")
        try:
            # Read the realized volatility file
            rv_data = pd.read_csv(rv_file, header=0)
            
            # Map columns based on actual names
            column_mapping = {
                rv_data.columns[0]: 'date',     # First column mapped to date
                rv_data.columns[1]: 'price',    # Second column mapped to price
                rv_data.columns[2]: 'rv_20',    # Subsequent columns mapped to volatility for different periods
                rv_data.columns[3]: 'rv_60',
                rv_data.columns[4]: 'rv_120',
                rv_data.columns[5]: 'rv_250'
            }
            rv_data = rv_data.rename(columns=column_mapping)
            
            # Convert date column to datetime format
            rv_data['date'] = pd.to_datetime(rv_data['date'])
            
            # Calculate 20-day realized volatility (non-annualized)
            rv_data['rv_20_daily'] = rv_data['rv_20'] / np.sqrt(252/20)
            
            print(f"Loaded realized volatility data with {len(rv_data)} records")
        except Exception as e:
            print(f"Warning: Could not load realized volatility data: {e}")
            rv_data = None
        
        # Preprocess data for GARCH+IV model
        # This reuses the function from GARCH+IV.py but we need to import data directly
        processed_data = pd.read_csv(spx_file)
        processed_data['Date'] = pd.to_datetime(processed_data['Date'])
        
        # Calculate returns again to ensure consistency
        processed_data['Returns'] = np.log(processed_data['Close']).diff() * 100
        processed_data = processed_data.dropna()
        
        # Load VIX data
        vix_data = pd.read_csv(vix_file)
        vix_data['Date'] = pd.to_datetime(vix_data['Date'])
        
        # 计算VIX的20天移动平均
        vix_data['VIX_20d_avg'] = vix_data['Close'].rolling(window=20).mean()
        vix_data['VIX_20d_avg_Daily'] = vix_data['VIX_20d_avg'] / np.sqrt(252/20)
        
        # Merge SPX returns with VIX data
        merged_data = pd.merge(
            processed_data[['Date', 'Returns']], 
            vix_data[['Date', 'Close']], 
            on='Date', 
            how='inner'
        )
        merged_data.rename(columns={'Close': 'VIX'}, inplace=True)
        
        # Convert VIX to daily volatility
        merged_data['VIX_Daily'] = merged_data['VIX'] / np.sqrt(252)
        
        # 1. Fit basic GARCH(1,1) model
        print("\nFitting GARCH(1,1) model...")
        garch_model = GARCH()
        garch_model.fit(stock_returns)
        garch_volatility = garch_model.volatility
        
        # 2. Fit GARCH+IV models
        print("\nFitting GARCH+IV models...")
        dates = merged_data['Date']
        returns = merged_data['Returns'].values
        implied_vol = merged_data['VIX_Daily'].values
        
        garchiv_model = GARCHIV()
        garchiv_model.fit(returns, implied_vol)
        garchiv_volatility = garchiv_model.forecast(returns, implied_vol)
        
        realized_garchiv_model = RealizedGARCHIV()
        realized_garchiv_model.fit(returns, implied_vol)
        realized_garchiv_volatility, _ = realized_garchiv_model.forecast(returns, implied_vol)
        
        # 3. Fit Realized GARCH(RV) model
        print("\nFitting Realized GARCH(RV) model...")
        # Use preprocessed data with simulated RV
        rv_model_data = preprocess_data(spx_file, simulate_rv=True)
        rv_dates = rv_model_data['Date']
        rv_returns = rv_model_data['Returns'].values
        rv = rv_model_data['RV'].values
        
        realized_garch_model = RealizedGARCH()
        realized_garch_model.fit(rv_returns, rv)
        realized_garch_volatility, _ = realized_garch_model.forecast(rv_returns, rv)
        
        # Create DataFrames for daily volatility estimates
        # Start with the GARCH model as the base (it has one more observation than returns)
        daily_vol_df = pd.DataFrame({
            'Date': stock_dates[1:],  # Skip first date to align with volatility
            'GARCH_Volatility': garch_volatility[1:]  # Skip first element to align with returns dates
        })
        
        # Add other volatility measures, ensuring they align with dates
        # Create DataFrames for each model's volatility
        garchiv_vol_df = pd.DataFrame({
            'Date': dates,
            'GARCHIV_Volatility': garchiv_volatility[1:len(returns)+1]
        })
        
        realized_garchiv_vol_df = pd.DataFrame({
            'Date': dates,
            'Realized_GARCHIV_Volatility': realized_garchiv_volatility[1:len(returns)+1]
        })
        
        realized_garch_vol_df = pd.DataFrame({
            'Date': rv_dates,
            'Realized_GARCH_RV_Volatility': realized_garch_volatility[1:len(rv_returns)+1]
        })
        
        # Add real realized volatility data if available
        if rv_data is not None:
            real_rv_df = pd.DataFrame({
                'Date': rv_data['date'],
                'Real_RV_20': rv_data['rv_20'],
                'Real_RV_20_Daily': rv_data['rv_20_daily']
            })
        
        # Merge all daily volatility DataFrames on Date
        daily_vol_combined = daily_vol_df.merge(
            garchiv_vol_df, on='Date', how='outer'
        ).merge(
            realized_garchiv_vol_df, on='Date', how='outer'
        ).merge(
            realized_garch_vol_df, on='Date', how='outer'
        )
        
        # Add real RV data if available
        if rv_data is not None:
            daily_vol_combined = daily_vol_combined.merge(
                real_rv_df, on='Date', how='outer'
            )
        
        # Sort by date
        daily_vol_combined = daily_vol_combined.sort_values('Date')
        
        # Calculate 20-day aggregated volatility for each model
        # First, we need at least 20 days of data
        if len(garch_volatility) > 20:
            # Calculate for each model
            garch_20d = calculate_20d_aggregated_volatility(garch_volatility)
            garchiv_20d = calculate_20d_aggregated_volatility(garchiv_volatility)
            realized_garchiv_20d = calculate_20d_aggregated_volatility(realized_garchiv_volatility)
            realized_garch_20d = calculate_20d_aggregated_volatility(realized_garch_volatility)
            
            # Create DataFrames for each model's 20-day aggregated volatility
            # Note: The dates for 20-day volatility start from the 20th day
            garch_20d_df = pd.DataFrame({
                'Date': stock_dates[20:len(garch_20d)+20],
                'GARCH_20d_Volatility': garch_20d
            })
            
            garchiv_20d_df = pd.DataFrame({
                'Date': dates[19:len(garchiv_20d)+19],
                'GARCHIV_20d_Volatility': garchiv_20d
            })
            
            realized_garchiv_20d_df = pd.DataFrame({
                'Date': dates[19:len(realized_garchiv_20d)+19],
                'Realized_GARCHIV_20d_Volatility': realized_garchiv_20d
            })
            
            # 创建但不使用Realized_GARCH_RV_20d_Volatility
            realized_garch_20d_df = pd.DataFrame({
                'Date': rv_dates[19:len(realized_garch_20d)+19],
                'Realized_GARCH_RV_20d_Volatility': realized_garch_20d
            })
            
            # Add real realized volatility if available
            if rv_data is not None:
                real_rv_20d_df = pd.DataFrame({
                    'Date': rv_data['date'],
                    'Real_RV_20d': rv_data['rv_20'],
                    'Real_RV_20d_Daily': rv_data['rv_20_daily']
                })
            
            # 添加VIX 20天移动平均数据
            if len(vix_data) >= 20:  # 确保VIX数据足够计算20天移动平均
                vix_20d_df = pd.DataFrame({
                    'Date': vix_data.dropna(subset=['VIX_20d_avg'])['Date'],
                    'VIX_20d_avg': vix_data.dropna(subset=['VIX_20d_avg'])['VIX_20d_avg'],
                    'VIX_20d_avg_Daily': vix_data.dropna(subset=['VIX_20d_avg'])['VIX_20d_avg_Daily']
                })
                
                # Merge all 20-day volatility DataFrames on Date - 不包含realized_garch_20d_df
                agg_20d_combined = garch_20d_df.merge(
                    garchiv_20d_df, on='Date', how='outer'
                ).merge(
                    realized_garchiv_20d_df, on='Date', how='outer'
                ).merge(
                    vix_20d_df, on='Date', how='outer'  # 添加VIX 20天移动平均
                )
            else:
                print("Warning: Not enough VIX data to calculate 20-day moving average")
                # 如果VIX数据不足，则不包含VIX移动平均
                agg_20d_combined = garch_20d_df.merge(
                    garchiv_20d_df, on='Date', how='outer'
                ).merge(
                    realized_garchiv_20d_df, on='Date', how='outer'
                )
            
            # Add real RV data if available
            if rv_data is not None:
                agg_20d_combined = agg_20d_combined.merge(
                    real_rv_20d_df, on='Date', how='outer'
                )
                
                # 重新排列列顺序
                cols = agg_20d_combined.columns.tolist()
                
                if len(vix_data) >= 20:  # 如果有VIX 20天移动平均数据
                    # 找出Date、实现波动率列和VIX平均列以外的所有列
                    other_cols = [col for col in cols if col != 'Date' and 
                                col != 'Real_RV_20d' and col != 'Real_RV_20d_Daily' and
                                col != 'VIX_20d_avg' and col != 'VIX_20d_avg_Daily']
                    # 重新排列：先是Date，然后是实现波动率列，然后是VIX平均列，最后是其它列
                    new_cols = ['Date', 'Real_RV_20d', 'Real_RV_20d_Daily', 
                                'VIX_20d_avg', 'VIX_20d_avg_Daily'] + other_cols
                else:
                    # 找出Date和实现波动率列以外的所有列
                    other_cols = [col for col in cols if col != 'Date' and 
                                col != 'Real_RV_20d' and col != 'Real_RV_20d_Daily']
                    # 重新排列：先是Date，然后是实现波动率列，最后是其它列
                    new_cols = ['Date', 'Real_RV_20d', 'Real_RV_20d_Daily'] + other_cols
                
                # 应用新的列顺序
                agg_20d_combined = agg_20d_combined[new_cols]
            
            # Sort by date
            agg_20d_combined = agg_20d_combined.sort_values('Date')
            
            # Export 20-day aggregated volatility to CSV
            # 对所有数值列保留5位小数
            for col in agg_20d_combined.columns:
                if col != 'Date' and agg_20d_combined[col].dtype in ['float64', 'float32']:
                    agg_20d_combined[col] = agg_20d_combined[col].round(5)
                    
            filepath = f'{output_dir}volatility_20day_aggregated.csv'
            saved_path, success = safe_to_csv(agg_20d_combined, filepath)
            if success:
                print(f"Exported 20-day aggregated volatility data to '{saved_path}'")
            else:
                print(f"Failed to export 20-day aggregated volatility data")
        
        # Export daily volatility to CSV
        # 对所有数值列保留5位小数
        for col in daily_vol_combined.columns:
            if col != 'Date' and daily_vol_combined[col].dtype in ['float64', 'float32']:
                daily_vol_combined[col] = daily_vol_combined[col].round(5)
                
        filepath = f'{output_dir}volatility_daily.csv'
        saved_path, success = safe_to_csv(daily_vol_combined, filepath)
        if success:
            print(f"Exported daily volatility data to '{saved_path}'")
        else:
            print(f"Failed to export daily volatility data")
        
        # Also include the VIX for reference
        vix_df = pd.DataFrame({
            'Date': vix_data['Date'],
            'VIX': vix_data['Close'].round(5),
            'VIX_Daily': vix_data['Close'].div(np.sqrt(252)).round(5)
        })
        
        filepath = f'{output_dir}vix_data.csv'
        saved_path, success = safe_to_csv(vix_df, filepath)
        if success:
            print(f"Exported VIX data to '{saved_path}'")
        else:
            print(f"Failed to export VIX data")
        
        # If realized volatility data is available, export it separately too
        if rv_data is not None:
            rv_df = pd.DataFrame({
                'Date': rv_data['date'],
                'RV_20': rv_data['rv_20'].round(5),
                'RV_20_Daily': rv_data['rv_20_daily'].round(5),
                'RV_60': rv_data['rv_60'].round(5),
                'RV_120': rv_data['rv_120'].round(5),
                'RV_250': rv_data['rv_250'].round(5)
            })
            
            filepath = f'{output_dir}realized_volatility.csv'
            saved_path, success = safe_to_csv(rv_df, filepath)
            if success:
                print(f"Exported realized volatility data to '{saved_path}'")
            else:
                print(f"Failed to export realized volatility data")
        
        # Generate a summary report
        print("\nVolatility Data Export Summary:")
        print(f"Daily volatility: {len(daily_vol_combined)} rows from {daily_vol_combined['Date'].min()} to {daily_vol_combined['Date'].max()}")
        print(f"Models included: GARCH(1,1), GARCH+IV, Realized GARCH(IV), Realized GARCH(RV)")
        
        if rv_data is not None:
            print(f"Real realized volatility: {len(rv_data)} rows included")
        
        if 'agg_20d_combined' in locals():
            print(f"20-day aggregated volatility: {len(agg_20d_combined)} rows from {agg_20d_combined['Date'].min()} to {agg_20d_combined['Date'].max()}")
        
        return True
        
    except Exception as e:
        print(f"Error running models and exporting data: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import sys
    import importlib.util
    import os
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Dynamic imports of the model classes from the actual python files
    try:
        # Import GARCH model from GARCH.py
        garch_path = os.path.join(current_dir, "GARCH.py")
        garch_spec = importlib.util.spec_from_file_location("garch_module", garch_path)
        garch_module = importlib.util.module_from_spec(garch_spec)
        garch_spec.loader.exec_module(garch_module)
        GARCH = garch_module.GARCH
        print(f"Successfully imported GARCH model from {garch_path}")
        
        # Import GARCH+IV models from GARCH+IV.py
        garchiv_path = os.path.join(current_dir, "GARCH+IV.py")
        garchiv_spec = importlib.util.spec_from_file_location("garchiv_module", garchiv_path)
        garchiv_module = importlib.util.module_from_spec(garchiv_spec)
        garchiv_spec.loader.exec_module(garchiv_module)
        GARCHIV = garchiv_module.GARCHIV
        RealizedGARCHIV = garchiv_module.RealizedGARCHIV
        print(f"Successfully imported GARCH+IV models from {garchiv_path}")
        
        # Import Realized GARCH(RV) model from GARCH+RV.py
        garch_rv_path = os.path.join(current_dir, "GARCH+RV.py")
        garch_rv_spec = importlib.util.spec_from_file_location("garch_rv_module", garch_rv_path)
        garch_rv_module = importlib.util.module_from_spec(garch_rv_spec)
        garch_rv_spec.loader.exec_module(garch_rv_module)
        RealizedGARCH = garch_rv_module.RealizedGARCH
        preprocess_data = garch_rv_module.preprocess_data
        print(f"Successfully imported GARCH+RV models from {garch_rv_path}")
        
        # Run main export function with imported model classes
        success = run_and_export_models(
            GARCH=GARCH,
            GARCHIV=GARCHIV,
            RealizedGARCHIV=RealizedGARCHIV,
            RealizedGARCH=RealizedGARCH,
            preprocess_data=preprocess_data
        )
        
        if success:
            print("\nVolatility data export completed successfully!")
        else:
            print("\nVolatility data export failed.")
            
    except Exception as e:
        print(f"Error importing models: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1) 