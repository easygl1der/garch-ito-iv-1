import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np
from test_simple import generate_high_frequency_data
from calc_RV import calc_RV 

# Load the SPX 5-minute sample data
file_path_5_min = 'frd_sample_index_SPX/SPX_5min_sample.csv'
file_path_1_day = 'frd_sample_index_SPX/SPX_1day_sample.csv'
# Check if the file exists
if not os.path.exists(file_path_5_min):
    print(f"Error: The file '{file_path_5_min}' does not exist.")
    print("Please check the file path and make sure the file is in the correct location.")
    # You might want to provide the absolute path instead
    print(f"Current working directory: {os.getcwd()}")
    print("Available files in current directory:", os.listdir())
    exit(1)

data_5_min = pd.read_csv(file_path_5_min)
data_1_day = pd.read_csv(file_path_1_day)

# Convert timestamp to datetime format
data_5_min['timestamp'] = pd.to_datetime(data_5_min['timestamp'], format='%Y/%m/%d %H:%M')
data_1_day['timestamp'] = pd.to_datetime(data_1_day['timestamp'])



# Extract the open prices as a sequence
open_prices_5_min = data_5_min['open'].values
open_prices_1_day = data_1_day['open'].values
close_prices_1_day = data_1_day['close'].values
last_day_close = close_prices_1_day[-1]
open_prices_1_day = np.append(open_prices_1_day, last_day_close)
# Convert to log prices if needed for analysis
log_prices_5_min = np.log(open_prices_5_min)
log_prices_1_day = np.log(open_prices_1_day)
print("1 day log prices:")
print(log_prices_1_day)
print("\nSequence of log open prices:")
print(log_prices_5_min)
print("\nLength of log open prices:", len(log_prices_5_min))



X = log_prices_5_min    
# Calculate daily log returns; Z_1 = Z[0]
Z = np.diff(log_prices_1_day)
print("\nDaily log returns:")
print(Z)
print("\nLength of daily log returns:", len(Z))

# Generate high-frequency data
m = 80  # Number of observations per period
Y = generate_high_frequency_data(X)

# Print the generated data
# print(f"Original prices: {open_prices}")
# print(f"Log prices X: {X}")
# Print perturbed log prices in groups of m
# print(f"Perturbed log prices Y (grouped by {m}):")
# for i in range(0, len(Y), m):
#     end_idx = min(i + m, len(Y))
#     print(f"Group {i//m + 1}: {Y[i:end_idx]}")
# print(f"Perturbation (Y-X): {Y-X}")

# Calculate the realized volatility
RV = calc_RV(Y, m)
print(f"Realized Volatility (RV): {RV}")
# print(f"Number of periods (n): {len(RV)}")
# print(f"Observations per period (m_i): {m}")
# print(f"Square root of m_i: {int(np.sqrt(m))}")

# # Print some of the intermediate parameters used in RV calculation
# sqrt_m = int(np.sqrt(m))
# # Calculate zeta
# zeta = 2 * sqrt_m * (sqrt_m + 1) / ((m + 1) * (sqrt_m - 1))
# print(f"Zeta parameter: {zeta}")

# # Print a_k coefficients
# print("a_k coefficients:")
# for k in range(1, sqrt_m + 1):
#     a_k = 12 * (k + sqrt_m) * (k - sqrt_m/2 - 1/2) / (sqrt_m * (m - 1))
#     print(f"  a_{k}: {a_k}")

# # Print K_k values
# print("K_k values:")
# for k in range(1, sqrt_m + 1):
#     K_k = sqrt_m + k
#     print(f"  K_{k}: {K_k}")

# # Calculate RV^K_i for different K values
# print("\nCalculating RV^K_i for different K values:")

# # Calculate RV^K_i for all periods and each K value
# for i in range(len(RV)):
#     print(f"\nPeriod {i+1}:")
    
#     # Calculate RV^K_i for each K value
#     for k in range(1, sqrt_m + 1):
#         K_k = sqrt_m + k
#         RV_K_i = 0
        
#         # Calculate the sum for the current K value
#         for r in range(K_k, m):
#             # Get the indices in the original Y array
#             current_idx = m*i + r
#             prev_idx = m*i + (r-K_k)
            
#             # Make sure we don't go out of bounds
#             if current_idx < len(Y) and prev_idx >= 0:
#                 RV_K_i += (Y[current_idx] - Y[prev_idx])**2
        
#         # Divide by K to get the final RV^K_i
#         RV_K_i = RV_K_i / K_k
        
#         print(f"  RV^{K_k}_{i+1} : {RV_K_i}")

# # Function to calculate RV^K_i for any period i and K value
# def calculate_RV_K_i(Y, i, K, m_i):
#     """
#     Calculate RV^K_i for a specific period i and K value
    
#     Parameters:
#     Y: Perturbed log price data
#     i: Period index (0-based)
#     K: K value
#     m_i: Number of observations per period
    
#     Returns:
#     RV^K_i: The realized volatility for the specified K and period i
#     """
#     RV_K_i = 0
    
#     for r in range(K, m_i):
#         current_idx = m_i*i + r
#         prev_idx = m_i*i + (r-K)
        
#         if current_idx < len(Y) and prev_idx >= 0:
#             RV_K_i += (Y[current_idx] - Y[prev_idx])**2
    
#     return RV_K_i / K

# Function to convert VIX index to option-implied volatility (IV)
def convert_vix_to_iv(vix_values):
    """
    Convert VIX index values to option-implied volatility (IV)
    
    The squared daily VIX index (multiplied by 10^-4) is used as the option-implied volatility.
    
    Parameters:
    vix_values: Array of VIX index values
    
    Returns:
    iv_values: Array of option-implied volatility values
    """
    # Square the VIX values and multiply by 10^-4
    iv_values = ((vix_values/np.sqrt(252)) ** 2) * (10 ** -4)
    
    return iv_values

# Example usage with VIX data
vix_data = np.array([46.98, 52.33, 33.62, 40.72, 37.56, 
                     30.89, 30.12, 29.65, 29.65, 30.57])

# Convert VIX to IV
iv_values = convert_vix_to_iv(vix_data)

print("VIX values:")
print(vix_data)
print("\nOption-implied volatility (IV) values:")
print(iv_values)



