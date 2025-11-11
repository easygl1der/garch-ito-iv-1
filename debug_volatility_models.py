import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import warnings
from datetime import datetime
warnings.filterwarnings('ignore')

# Import model classes
from GARCH import GARCH

# 由于文件名包含特殊字符，需要使用importlib导入
import importlib.util
import sys

def import_module_from_file(module_name, file_path):
    """从文件路径导入模块"""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module

# 导入GARCH+IV模块
garch_iv_module = import_module_from_file("garch_iv", "GARCH+IV.py")
GARCHIV = garch_iv_module.GARCHIV
RealizedGARCHIV = garch_iv_module.RealizedGARCHIV
preprocess_iv_data = garch_iv_module.preprocess_data

# 导入GARCH+RV模块
garch_rv_module = import_module_from_file("garch_rv", "GARCH+RV.py")
RealizedGARCH = garch_rv_module.RealizedGARCH
preprocess_rv_data = garch_rv_module.preprocess_data

def debug_volatility_models():
    """
    系统性调试波动率模型，找出为什么理论预期与实际结果不符的原因
    """
    print("="*80)
    print("波动率模型调试脚本")
    print("="*80)
    
    # 创建输出目录
    output_dir = "output/debug/"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 1. 数据加载和预处理调试
    print("\n1. 数据加载和预处理调试")
    print("-" * 50)
    
    try:
        # 加载SPX和VIX数据用于GARCH+IV模型
        print("加载SPX和VIX数据...")
        iv_data = preprocess_iv_data('^spx_d (1).csv', 'VIX_History.csv')
        print(f"IV数据处理完成: {len(iv_data)} 行")
        
        # 提取数据
        dates = iv_data['Date']
        returns = iv_data['Returns'].values
        iv = iv_data['VIX_Daily'].values
        
        # 加载SPX数据用于GARCH+RV模型
        print("处理RV数据...")
        rv_data = preprocess_rv_data('^spx_d (1).csv', simulate_rv=True)
        rv = rv_data['RV'].values
        
        # 数据质量检查
        print(f"\n数据质量检查:")
        print(f"收益率序列 - 长度: {len(returns)}, 均值: {np.mean(returns):.6f}, 标准差: {np.std(returns):.6f}")
        print(f"IV序列 - 长度: {len(iv)}, 均值: {np.mean(iv):.6f}, 标准差: {np.std(iv):.6f}")
        print(f"RV序列 - 长度: {len(rv)}, 均值: {np.mean(rv):.6f}, 标准差: {np.std(rv):.6f}")
        
        # 检查数据对齐
        min_len = min(len(returns), len(iv), len(rv))
        returns = returns[:min_len]
        iv = iv[:min_len]
        rv = rv[:min_len]
        dates = dates[:min_len]
        
        print(f"数据对齐后长度: {min_len}")
        
    except Exception as e:
        print(f"数据加载失败: {e}")
        return
    
    # 2. 基础GARCH模型调试
    print("\n2. 基础GARCH模型调试")
    print("-" * 50)
    
    try:
        print("拟合基础GARCH(1,1)模型...")
        garch_model = GARCH()
        garch_model.fit(returns)
        
        if garch_model.is_fitted:
            garch_vol = garch_model.volatility
            print(f"GARCH模型参数: ω={garch_model.omega:.6f}, α={garch_model.alpha:.6f}, β={garch_model.beta:.6f}")
            print(f"持续性 (α+β): {garch_model.alpha + garch_model.beta:.6f}")
            print(f"预测波动率 - 均值: {np.mean(garch_vol):.6f}, 标准差: {np.std(garch_vol):.6f}")
        else:
            print("GARCH模型拟合失败!")
            return
    except Exception as e:
        print(f"GARCH模型拟合错误: {e}")
        return
    
    # 3. GARCH+IV模型调试
    print("\n3. GARCH+IV模型调试")
    print("-" * 50)
    
    try:
        print("拟合GARCH+IV模型...")
        garch_iv_model = GARCHIV()
        garch_iv_model.fit(returns, iv)
        
        if garch_iv_model.params is not None:
            garch_iv_vol = garch_iv_model.forecast(returns, iv)
            garch_iv_vol = garch_iv_vol[1:len(returns)+1]  # 去掉初始值
            print(f"GARCH+IV模型参数: ω={garch_iv_model.omega:.6f}, γ={garch_iv_model.gamma:.6f}, β={garch_iv_model.beta:.6f}, η={garch_iv_model.eta:.6f}")
            print(f"持续性 (γ+β): {garch_iv_model.gamma + garch_iv_model.beta:.6f}")
            print(f"预测波动率 - 均值: {np.mean(garch_iv_vol):.6f}, 标准差: {np.std(garch_iv_vol):.6f}")
        else:
            print("GARCH+IV模型拟合失败!")
            return
    except Exception as e:
        print(f"GARCH+IV模型拟合错误: {e}")
        return
    
    # 4. Realized GARCH(RV)模型调试
    print("\n4. Realized GARCH(RV)模型调试")
    print("-" * 50)
    
    try:
        print("拟合Realized GARCH(RV)模型...")
        realized_garch_model = RealizedGARCH()
        realized_garch_model.fit(returns, rv)
        
        if realized_garch_model.params is not None:
            realized_garch_vol = realized_garch_model.volatility(returns, rv)
            realized_garch_vol = realized_garch_vol[1:len(returns)+1]  # 去掉初始值
            print(f"Realized GARCH(RV)模型参数:")
            print(f"  ω={realized_garch_model.omega:.6f}, γ={realized_garch_model.gamma:.6f}, η={realized_garch_model.eta:.6f}")
            print(f"  a={realized_garch_model.a:.6f}, b={realized_garch_model.b:.6f}, σ_u={realized_garch_model.sigma_u:.6f}")
            print(f"持续性 (γ+η): {realized_garch_model.gamma + realized_garch_model.eta:.6f}")
            print(f"预测波动率 - 均值: {np.mean(realized_garch_vol):.6f}, 标准差: {np.std(realized_garch_vol):.6f}")
        else:
            print("Realized GARCH(RV)模型拟合失败!")
            return
    except Exception as e:
        print(f"Realized GARCH(RV)模型拟合错误: {e}")
        return
    
    # 5. 创建"真实"RV作为参考
    print("\n5. 创建参考波动率")
    print("-" * 50)
    
    # 使用更精确的方法计算参考RV（基于收益率的平方，但使用更少的平滑）
    reference_rv = returns**2  # 最简单的RV估计
    # 应用轻微平滑以减少噪声
    reference_rv = pd.Series(reference_rv).rolling(window=2).mean().fillna(method='bfill').values
    
    print(f"参考RV - 均值: {np.mean(reference_rv):.6f}, 标准差: {np.std(reference_rv):.6f}")
    
    # 6. 误差分析
    print("\n6. 误差分析")
    print("-" * 50)
    
    def calculate_errors(predicted, actual, model_name):
        """计算误差指标"""
        bias = np.mean(predicted - actual)
        mae = np.mean(np.abs(predicted - actual))
        rmse = np.sqrt(np.mean((predicted - actual)**2))
        
        # 避免除零错误
        actual_nonzero = actual[actual != 0]
        predicted_nonzero = predicted[actual != 0]
        if len(actual_nonzero) > 0:
            mape = np.mean(np.abs((predicted_nonzero - actual_nonzero) / actual_nonzero)) * 100
        else:
            mape = np.nan
        
        return {
            'Model': model_name,
            'Bias': bias,
            'MAE': mae,
            'RMSE': rmse,
            'MAPE': mape
        }
    
    # 计算相对于参考RV的误差
    print("计算相对于参考RV的误差:")
    garch_errors = calculate_errors(garch_vol, reference_rv, 'GARCH')
    garch_iv_errors = calculate_errors(garch_iv_vol, reference_rv, 'GARCH+IV')
    realized_garch_errors = calculate_errors(realized_garch_vol, reference_rv, 'Realized GARCH(RV)')
    
    # 计算相对于模拟RV的误差
    print("\n计算相对于模拟RV的误差:")
    garch_errors_rv = calculate_errors(garch_vol, rv, 'GARCH (vs RV)')
    garch_iv_errors_rv = calculate_errors(garch_iv_vol, rv, 'GARCH+IV (vs RV)')
    realized_garch_errors_rv = calculate_errors(realized_garch_vol, rv, 'Realized GARCH(RV) (vs RV)')
    
    # 输出误差结果
    error_results = [garch_errors, garch_iv_errors, realized_garch_errors]
    error_results_rv = [garch_errors_rv, garch_iv_errors_rv, realized_garch_errors_rv]
    
    print("\n相对于参考RV的误差:")
    for result in error_results:
        print(f"{result['Model']}: Bias={result['Bias']:.6f}, MAE={result['MAE']:.6f}, RMSE={result['RMSE']:.6f}, MAPE={result['MAPE']:.2f}%")
    
    print("\n相对于模拟RV的误差:")
    for result in error_results_rv:
        print(f"{result['Model']}: Bias={result['Bias']:.6f}, MAE={result['MAE']:.6f}, RMSE={result['RMSE']:.6f}, MAPE={result['MAPE']:.2f}%")
    
    # 7. 数据相关性分析
    print("\n7. 数据相关性分析")
    print("-" * 50)
    
    print(f"收益率与IV的相关性: {np.corrcoef(returns, iv)[0,1]:.4f}")
    print(f"收益率与模拟RV的相关性: {np.corrcoef(returns, rv)[0,1]:.4f}")
    print(f"IV与模拟RV的相关性: {np.corrcoef(iv, rv)[0,1]:.4f}")
    print(f"参考RV与模拟RV的相关性: {np.corrcoef(reference_rv, rv)[0,1]:.4f}")
    
    # 8. 可视化调试
    print("\n8. 生成调试图表")
    print("-" * 50)
    
    # 创建调试图表
    fig, axes = plt.subplots(3, 2, figsize=(15, 12))
    
    # 原始数据
    axes[0,0].plot(dates, returns, 'b-', alpha=0.7, label='Returns')
    axes[0,0].set_title('收益率序列')
    axes[0,0].set_ylabel('收益率')
    axes[0,0].grid(True)
    axes[0,0].legend()
    
    axes[0,1].plot(dates, iv, 'r-', alpha=0.7, label='IV (VIX)')
    axes[0,1].plot(dates, rv, 'g-', alpha=0.7, label='模拟RV')
    axes[0,1].plot(dates, reference_rv, 'orange', alpha=0.7, label='参考RV')
    axes[0,1].set_title('波动率数据比较')
    axes[0,1].set_ylabel('波动率')
    axes[0,1].grid(True)
    axes[0,1].legend()
    
    # 模型预测比较
    axes[1,0].plot(dates, garch_vol, 'b-', label='GARCH')
    axes[1,0].plot(dates, garch_iv_vol, 'r-', label='GARCH+IV')
    axes[1,0].plot(dates, realized_garch_vol, 'g-', label='Realized GARCH(RV)')
    axes[1,0].plot(dates, reference_rv, 'orange', alpha=0.5, label='参考RV')
    axes[1,0].set_title('模型预测波动率比较')
    axes[1,0].set_ylabel('波动率')
    axes[1,0].grid(True)
    axes[1,0].legend()
    
    # 误差比较
    models = ['GARCH', 'GARCH+IV', 'Realized GARCH(RV)']
    mae_values = [result['MAE'] for result in error_results]
    rmse_values = [result['RMSE'] for result in error_results]
    
    x = np.arange(len(models))
    width = 0.35
    
    axes[1,1].bar(x - width/2, mae_values, width, label='MAE', alpha=0.8)
    axes[1,1].bar(x + width/2, rmse_values, width, label='RMSE', alpha=0.8)
    axes[1,1].set_xlabel('模型')
    axes[1,1].set_ylabel('误差值')
    axes[1,1].set_title('误差比较（相对于参考RV）')
    axes[1,1].set_xticks(x)
    axes[1,1].set_xticklabels(models, rotation=45)
    axes[1,1].legend()
    axes[1,1].grid(True)
    
    # 预测误差时间序列
    garch_error = garch_vol - reference_rv
    garch_iv_error = garch_iv_vol - reference_rv
    realized_garch_error = realized_garch_vol - reference_rv
    
    axes[2,0].plot(dates, garch_error, 'b-', alpha=0.7, label='GARCH误差')
    axes[2,0].plot(dates, garch_iv_error, 'r-', alpha=0.7, label='GARCH+IV误差')
    axes[2,0].plot(dates, realized_garch_error, 'g-', alpha=0.7, label='Realized GARCH(RV)误差')
    axes[2,0].axhline(y=0, color='black', linestyle='--', alpha=0.5)
    axes[2,0].set_title('预测误差时间序列')
    axes[2,0].set_xlabel('日期')
    axes[2,0].set_ylabel('误差')
    axes[2,0].grid(True)
    axes[2,0].legend()
    
    # 误差分布
    axes[2,1].hist(garch_error, bins=30, alpha=0.5, label='GARCH', density=True)
    axes[2,1].hist(garch_iv_error, bins=30, alpha=0.5, label='GARCH+IV', density=True)
    axes[2,1].hist(realized_garch_error, bins=30, alpha=0.5, label='Realized GARCH(RV)', density=True)
    axes[2,1].set_title('误差分布')
    axes[2,1].set_xlabel('误差值')
    axes[2,1].set_ylabel('密度')
    axes[2,1].legend()
    axes[2,1].grid(True)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'volatility_models_debug.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 9. 保存调试结果
    print("\n9. 保存调试结果")
    print("-" * 50)
    
    # 保存误差结果
    error_df = pd.DataFrame(error_results + error_results_rv)
    error_df.to_csv(os.path.join(output_dir, 'debug_error_analysis.csv'), index=False)
    
    # 保存模型预测结果
    results_df = pd.DataFrame({
        'Date': dates,
        'Returns': returns,
        'IV': iv,
        'Simulated_RV': rv,
        'Reference_RV': reference_rv,
        'GARCH_Volatility': garch_vol,
        'GARCH_IV_Volatility': garch_iv_vol,
        'Realized_GARCH_RV_Volatility': realized_garch_vol
    })
    results_df.to_csv(os.path.join(output_dir, 'debug_model_predictions.csv'), index=False)
    
    print(f"调试结果已保存到 {output_dir}")
    
    # 10. 总结和建议
    print("\n10. 调试总结和建议")
    print("="*50)
    
    # 按MAE排序，找出表现最好的模型
    mae_ranking = sorted(error_results, key=lambda x: x['MAE'])
    print("模型表现排名（按MAE，越小越好）:")
    for i, result in enumerate(mae_ranking, 1):
        print(f"{i}. {result['Model']}: MAE={result['MAE']:.6f}")
    
    # 分析可能的问题
    print("\n可能的问题分析:")
    
    # 检查RV数据质量
    if np.mean(rv) > np.mean(reference_rv) * 2:
        print("⚠️  模拟RV数据可能过大，建议检查Parkinson估计量的计算")
    
    # 检查模型参数
    if realized_garch_model.gamma + realized_garch_model.eta > 0.99:
        print("⚠️  Realized GARCH模型持续性过高，可能导致模型不稳定")
    
    # 检查数据相关性
    if abs(np.corrcoef(iv, reference_rv)[0,1]) < 0.3:
        print("⚠️  IV与参考RV相关性较低，可能影响GARCH+IV模型表现")
    
    print("\n调试完成！")


if __name__ == "__main__":
    debug_volatility_models() 