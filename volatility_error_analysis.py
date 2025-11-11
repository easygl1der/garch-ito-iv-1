import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

def calculate_error_metrics(predicted, actual, name="Model"):
    """
    Calculate error metrics for volatility predictions
    
    Parameters:
    predicted - Predicted volatility series
    actual - Actual realized volatility series
    name - Model name
    
    Returns:
    Dictionary containing error metrics
    """
    # Ensure data lengths match
    min_len = min(len(predicted), len(actual))
    predicted = predicted[-min_len:]
    actual = actual[-min_len:]
    
    # Remove potential NaN values
    mask = ~np.isnan(predicted) & ~np.isnan(actual)
    if not np.any(mask):
        print(f"Warning: {name} has no valid data points for comparison")
        return {
            "Model": name,
            "Data Points": 0,
            "Bias": np.nan,
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan
        }
    
    predicted = predicted[mask]
    actual = actual[mask]
    
    # Ensure there are no zeros in actual values to avoid division by zero in MAPE
    mape_mask = actual != 0
    if not np.any(mape_mask):
        mape = np.nan
    else:
        mape = np.mean(np.abs((predicted[mape_mask] - actual[mape_mask]) / actual[mape_mask])) * 100
    
    # Calculate error metrics
    bias = np.mean(predicted - actual)
    mae = np.mean(np.abs(predicted - actual))
    rmse = np.sqrt(np.mean((predicted - actual) ** 2))
    
    # Return results
    return {
        "Model": name,
        "Data Points": len(predicted),
        "Bias": bias,
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape
    }

def analyze_volatility_errors(daily_file=None, aggregated_file=None, output_dir="output/"):
    """
    Analyze prediction errors of different volatility models
    
    Parameters:
    daily_file - Path to daily volatility data file
    aggregated_file - Path to aggregated volatility data file
    output_dir - Output directory
    """
    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    results = []
    
    # Analyze daily volatility errors
    if daily_file and os.path.exists(daily_file):
        print(f"Analyzing daily volatility errors - File: {daily_file}")
        daily_data = pd.read_csv(daily_file)
        daily_data['Date'] = pd.to_datetime(daily_data['Date'])
        
        # Check if real RV data is included
        if 'Real_RV_20' in daily_data.columns:
            reference = 'Real_RV_20_Daily'  # Use non-annualized real RV as reference
            
            # Check which volatility columns are available for comparison
            vol_columns = [col for col in daily_data.columns if '_Volatility' in col]
            
            for col in vol_columns:
                model_name = col.replace('_Volatility', '')
                metrics = calculate_error_metrics(
                    daily_data[col].values, 
                    daily_data[reference].values,
                    name=f"{model_name} (Daily)"
                )
                results.append(metrics)
                
            # If VIX data is available, calculate its errors too
            if 'VIX_Daily' in daily_data.columns:
                metrics = calculate_error_metrics(
                    daily_data['VIX_Daily'].values,
                    daily_data[reference].values,
                    name="VIX (Daily)"
                )
                results.append(metrics)
        else:
            print("Warning: No real RV data found in daily volatility data, cannot calculate errors")
    
    # Analyze aggregated volatility errors
    if aggregated_file and os.path.exists(aggregated_file):
        print(f"Analyzing aggregated volatility errors - File: {aggregated_file}")
        agg_data = pd.read_csv(aggregated_file)
        agg_data['Date'] = pd.to_datetime(agg_data['Date'])
        
        # Check if real RV data is included
        if 'Real_RV_20d' in agg_data.columns:
            reference = 'Real_RV_20d_Daily'  # Use non-annualized real RV as reference
            
            # Check which volatility columns are available for comparison
            vol_columns = [col for col in agg_data.columns if '_Volatility' in col or '_20d_' in col]
            
            # Exclude real RV columns
            vol_columns = [col for col in vol_columns if col != reference and col != 'Real_RV_20d']
            
            for col in vol_columns:
                if '_Volatility' in col:
                    model_name = col.replace('_20d_Volatility', '').replace('_Volatility', '')
                    name = f"{model_name} (20-day Aggregated)"
                elif '_20d_avg' in col:
                    model_name = col.replace('_Daily', '')
                    name = model_name
                else:
                    name = col
                
                metrics = calculate_error_metrics(
                    agg_data[col].values, 
                    agg_data[reference].values,
                    name=name
                )
                results.append(metrics)
        else:
            print("Warning: No real RV data found in aggregated volatility data, cannot calculate errors")
    
    # No valid data
    if not results:
        print("Error: No valid volatility data or real RV data found for error analysis")
        return
    
    # Create results DataFrame
    results_df = pd.DataFrame(results)
    
    # Print results
    print("\nVolatility Model Error Analysis Results:")
    print(results_df.to_string(index=False))
    
    # Save results to CSV file
    output_file = os.path.join(output_dir, "volatility_error_metrics.csv")
    results_df.to_csv(output_file, index=False)
    print(f"\nResults saved to: {output_file}")
    
    # Create error comparison chart
    plt.figure(figsize=(12, 8))
    
    # Absolute error metrics: MAE and RMSE
    plt.subplot(2, 1, 1)
    x = np.arange(len(results_df))
    width = 0.35
    
    plt.bar(x - width/2, results_df['MAE'], width, label='MAE')
    plt.bar(x + width/2, results_df['RMSE'], width, label='RMSE')
    
    plt.xticks(x, results_df['Model'], rotation=45, ha='right')
    plt.ylabel('Error Value')
    plt.title('Volatility Models - MAE and RMSE Comparison')
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Bias and percentage error
    plt.subplot(2, 1, 2)
    plt.bar(x - width/2, results_df['Bias'], width, label='Bias')
    plt.bar(x + width/2, results_df['MAPE'], width, label='MAPE (%)')
    
    plt.xticks(x, results_df['Model'], rotation=45, ha='right')
    plt.ylabel('Error Value')
    plt.title('Volatility Models - Bias and MAPE Comparison')
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    
    # Save chart
    plt.savefig(os.path.join(output_dir, "volatility_error_comparison.png"), dpi=300)
    plt.close()
    
    # Create individual error metric charts
    metrics = ['Bias', 'MAE', 'RMSE', 'MAPE']
    for metric in metrics:
        plt.figure(figsize=(10, 6))
        bars = plt.bar(results_df['Model'], results_df[metric])
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.4f}',
                    ha='center', va='bottom', rotation=0)
        
        plt.title(f'Volatility Models - {metric} Comparison')
        plt.xticks(rotation=45, ha='right')
        plt.ylabel(metric)
        plt.grid(axis='y', linestyle='--', alpha=0.7)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f"volatility_{metric}_comparison.png"), dpi=300)
        plt.close()
    
    return results_df

def analyze_rolling_errors(daily_file=None, window_size=20, output_dir="output/"):
    """
    Analyze rolling window errors to observe error changes over time
    
    Parameters:
    daily_file - Path to daily volatility data file
    window_size - Rolling window size
    output_dir - Output directory
    """
    if not daily_file or not os.path.exists(daily_file):
        print("Error: Daily volatility data file not found")
        return
    
    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"Analyzing rolling window errors - File: {daily_file}, Window size: {window_size}")
    daily_data = pd.read_csv(daily_file)
    daily_data['Date'] = pd.to_datetime(daily_data['Date'])
    
    # Check if real RV data is included
    if 'Real_RV_20_Daily' not in daily_data.columns:
        print("Warning: No real RV data found in daily volatility data, cannot calculate rolling errors")
        return
    
    reference = 'Real_RV_20_Daily'
    
    # Check which volatility columns are available for comparison
    vol_columns = [col for col in daily_data.columns if '_Volatility' in col]
    if 'VIX_Daily' in daily_data.columns:
        vol_columns.append('VIX_Daily')
    
    # Create rolling window errors
    rolling_metrics = []
    
    # Sort by date
    daily_data = daily_data.sort_values('Date')
    
    # Calculate rolling errors for each model
    for col in vol_columns:
        if '_Volatility' in col:
            model_name = col.replace('_Volatility', '')
        else:
            model_name = col
        
        # Calculate rolling errors
        bias_series = (daily_data[col] - daily_data[reference]).rolling(window=window_size).mean()
        mae_series = (daily_data[col] - daily_data[reference]).abs().rolling(window=window_size).mean()
        rmse_series = np.sqrt(((daily_data[col] - daily_data[reference])**2).rolling(window=window_size).mean())
        
        # Ensure no division by zero
        mape_series = ((daily_data[col] - daily_data[reference]).abs() / daily_data[reference].abs())
        mape_series = mape_series.replace([np.inf, -np.inf], np.nan).rolling(window=window_size).mean() * 100
        
        rolling_metrics.append({
            "Model": model_name,
            "Date": daily_data['Date'],
            "Bias": bias_series,
            "MAE": mae_series,
            "RMSE": rmse_series,
            "MAPE": mape_series
        })
    
    # Plot rolling error charts
    metrics = ['Bias', 'MAE', 'RMSE', 'MAPE']
    for metric in metrics:
        plt.figure(figsize=(12, 6))
        
        for model_data in rolling_metrics:
            plt.plot(model_data['Date'], model_data[metric], label=model_data['Model'])
        
        plt.title(f'{window_size}-day Rolling {metric}')
        plt.xlabel('Date')
        plt.ylabel(metric)
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()
        
        # Save chart
        plt.savefig(os.path.join(output_dir, f"rolling_{metric}_{window_size}d.png"), dpi=300)
        plt.close()
    
    print(f"Rolling error analysis completed, charts saved to: {output_dir}")
    
    return rolling_metrics

if __name__ == "__main__":
    # File path setup
    daily_file = "output/volatility_daily.csv"
    aggregated_file = "output/volatility_20day_aggregated.csv"
    output_dir = "output/error_analysis/"
    
    # Analyze volatility errors
    results = analyze_volatility_errors(daily_file, aggregated_file, output_dir)
    
    # Analyze rolling window errors (using 20-day window)
    rolling_results = analyze_rolling_errors(daily_file, window_size=20, output_dir=output_dir)
    
    print("\nError analysis completed!")