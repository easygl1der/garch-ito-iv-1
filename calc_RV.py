def calc_RV(Y, m_i):
    """
    计算实现波动率 RV_i
    
    参数:
    Y: 价格过程数组
    m_i: 第i个周期的观测数
    
    返回:
    RV: 实现波动率数列，长度为n
    """
    n = len(Y) // m_i  # 计算总周期数
    RV = np.zeros(n)
    
    for i in range(n):
        start_idx = i * m_i
        end_idx = (i + 1) * m_i
        Y_period = Y[start_idx:end_idx]  # Current period's price data
        
        sqrt_m_i = int(np.sqrt(m_i))
        
        # 计算不同K值的RV^K_i
        RV_K = {}
        for k in range(1, sqrt_m_i + 1):
            K_k = sqrt_m_i + k
            RV_K[K_k] = 0
            for r in range(K_k, m_i):
                RV_K[K_k] += (Y_period[r] - Y_period[r - K_k])**2
            RV_K[K_k] = RV_K[K_k] / K_k
        
        # 计算系数a_k
        a_k = {}
        for k in range(1, sqrt_m_i + 1):
            a_k[k] = 12 * (k + sqrt_m_i) * (k - sqrt_m_i/2 - 1/2) / (sqrt_m_i * (m_i - 1))
        
        # 计算ζ
        zeta = 2 * sqrt_m_i * (sqrt_m_i + 1) / ((m_i + 1) * (sqrt_m_i - 1))
        
        # 计算当前周期的RV_i
        RV_i = 0
        for k in range(1, sqrt_m_i + 1):
            K_k = sqrt_m_i + k
            RV_i += a_k[k] * RV_K[K_k]
        
        # 添加ζ(RV^K_1 - RV^K_sqrt(m_i))项
        K_1 = sqrt_m_i + 1
        K_sqrt_m_i = sqrt_m_i + sqrt_m_i
        RV_i += zeta * (RV_K[K_1] - RV_K[K_sqrt_m_i])
        
        RV[i] = RV_i
    
    return RV