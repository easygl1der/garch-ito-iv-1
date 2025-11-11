import numpy as np
from scipy.optimize import minimize

def objective_function(x, params):
    """
    定义目标函数，这里只是一个示例，请根据实际需求修改
    x: 自变量
    params: 参数向量
    """
    # 示例：二次函数 f(x) = a*x^2 + b*x + c
    a, b, c = params
    return -(a * x**2 + b * x + c)  # 取负号是因为minimize函数求最小值，而我们要求最大值

def find_maximum(params, initial_guess=0, bounds=None):
    """
    求取函数在给定参数向量下的最大值
    params: 参数向量，例如 [a, b, c]
    initial_guess: 初始猜测值
    bounds: 自变量的边界，例如 [(-10, 10)]
    """
    result = minimize(objective_function, initial_guess, args=(params,), bounds=bounds)
    
    if result.success:
        x_max = result.x[0]
        max_value = -result.fun  # 因为我们在目标函数中取了负号，所以这里要再取负
        return x_max, max_value
    else:
        print("优化失败:", result.message)
        return None, None

# 示例使用
if __name__ == "__main__":
    # 参数向量 [a, b, c] 对应于函数 f(x) = a*x^2 + b*x + c
    params = [-1, 4, 2]  # 这里定义了一个开口向下的抛物线
    
    # 设定自变量的搜索范围
    bounds = [(-10, 10)]
    
    # 求最大值
    x_max, max_value = find_maximum(params, initial_guess=0, bounds=bounds)
    
    print(f"最大值点: x = {x_max}")
    print(f"最大值: f(x) = {max_value}")
