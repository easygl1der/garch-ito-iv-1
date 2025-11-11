import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Read CSV file
file_path = 'SPX.GI-波动率统计-20250425.csv'
# Use header=0 to indicate the first row is the header
df = pd.read_csv(file_path, header=0)

# View column names and create mapping
print("Original column names:", df.columns.tolist())

# Map columns based on actual names - assuming first column is date, second is price, followed by volatility for different periods
# Rename columns to match code logic
column_mapping = {
    df.columns[0]: 'date',     # First column mapped to date
    df.columns[1]: 'price',    # Second column mapped to price
    df.columns[2]: 'rv_20',    # Subsequent columns mapped to volatility for different periods
    df.columns[3]: 'rv_60',
    df.columns[4]: 'rv_120',
    df.columns[5]: 'rv_250'
}
df = df.rename(columns=column_mapping)

# Convert date column to datetime format
df['date'] = pd.to_datetime(df['date'])  # Automatically detect date format

# Calculate 20-day realized volatility (non-annualized)
# Assuming original data is annualized, divide by sqrt(252) to convert to daily volatility
df['rv_20_daily'] = df['rv_20'] / np.sqrt(252/20)

# Print results
print("20-day Realized Volatility (non-annualized):")
print(df[['date', 'price', 'rv_20', 'rv_20_daily']].tail(20))

# Visualization
plt.figure(figsize=(12, 6))
plt.plot(df['date'].tail(100), df['rv_20_daily'].tail(100), label='20-day Realized Volatility (non-annualized)')
plt.title('SPX 20-day Realized Volatility (non-annualized)')
plt.xlabel('Date')
plt.ylabel('Volatility')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
