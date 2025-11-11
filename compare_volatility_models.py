import pandas as pd
import matplotlib.pyplot as plt
import os
import warnings

warnings.filterwarnings('ignore')

def plot_volatility_comparison(aggregated_file="output/volatility_20day_aggregated.csv", 
                               output_dir="figures/"):
    """
    绘制 GARCH 类模型、真实波动率和 VIX 的 20 天聚合波动率对比图。

    参数:
    aggregated_file - 包含 20 天聚合波动率和真实 RV 的 CSV 文件路径。
    output_dir - 图片保存目录。
    """
    print(f"Loading data from {aggregated_file}...")

    # 检查文件是否存在
    if not os.path.exists(aggregated_file):
        print(f"Error: Aggregated volatility file not found at {aggregated_file}")
        return

    # 创建输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    try:
        # 加载数据
        agg_data = pd.read_csv(aggregated_file)

        # 转换日期列
        agg_data['Date'] = pd.to_datetime(agg_data['Date'])
        
        # 按日期排序
        agg_data = agg_data.sort_values('Date')

        print("Data loaded successfully.")

        # 定义要绘制的列和对应的标签 (使用 20 天聚合数据)
        plot_columns = {
            'GARCH_20d_Volatility': 'GARCH',
            'GARCHIV_20d_Volatility': 'GARCH+IV',
            'Realized_GARCHIV_20d_Volatility': 'Realized GARCH+IV',
            'Real_RV_20d_Daily': 'Realized Volatility (RV)', # 使用非年化的真实RV
            'VIX_20d_avg_Daily': 'VIX (20d Avg)' # 使用 20 天平均 VIX
        }

        # 开始绘图
        plt.figure(figsize=(14, 8))

        for col, label in plot_columns.items():
            if col in agg_data.columns:
                plt.plot(agg_data['Date'], agg_data[col], label=label, alpha=0.8)
            else:
                print(f"Warning: Column '{col}' not found in the data.")

        # 设置图表样式
        plt.title('20-Day Aggregated Volatility Models Comparison')
        plt.xlabel('Date')
        plt.ylabel('20-Day Aggregated Volatility (×10$^{-2}$)')
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()

        # 保存图表
        output_path = os.path.join(output_dir, "all_models_20day_aggregated_comparison.png")
        plt.savefig(output_path, dpi=300)
        print(f"Comparison plot saved to: {output_path}")
        plt.close()

    except Exception as e:
        print(f"An error occurred during plotting: {e}")

if __name__ == "__main__":
    plot_volatility_comparison() 