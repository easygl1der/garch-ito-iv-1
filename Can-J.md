Now we have data:
- The SPX 5 min intraday sample from 2025/4/7 9:30 to 2025/4/21/16:05
	- The SPX **1 min** intraday sample from 2025/4/7 9:30 to 2025/4/21/16:05
	- [Where Can I Find Historical Intraday SPY (ETF Data for FREE? : r/algotrading](https://www.reddit.com/r/algotrading/comments/nrarhf/where_can_i_find_historical_intraday_spy_etf_data/)
- The SPX 1 day sample from 2025/4/7 to 2025/4/21
	- [^SPX - S&P 500 - U.S. - Stooq](https://stooq.com/q/d/?f=20200424&t=20250423&s=%5Espx&c=0)
	- Intraday: (8.99 dollar per month)
		- https://marketstack.com/pricing
- VIX from 2025/4/1 to 2025/4/23
	- [Volatility S&P 500 Historical Data - Investing.com India](https://in.investing.com/indices/volatility-s-p-500-historical-data)
	- We take the squared daily VIX index (multiplied by $10^{-4}$) as the option-implied volatility
- RV every day from wind
	- We have the average of volatility during 20,60,120,250 trading days before.
	- 

- Guide to use api key:
	-  [Polygon.io Python Tutorial | Gathering Basic Stock Data](https://www.youtube.com/watch?v=cf6AUgpJn8w&t=113s)

## GARCH-Ito-IV model

> What we study is the integrated volatility $\int_{n-1}^{n} \sigma_{t}^2 \, \mathrm{d}t$.

> [!def] GARCH-Itô-IV model
> We say that a $\log$ security price $X_t$, for $t \in[0,+\infty)$, follows a **GARCH-Itô-IV model** if it satisfies
> $$
> \begin{aligned}
> \mathrm{d} X_t & =\mu_t \mathrm{~d} t+\sigma_t \mathrm{~d} B_t \\
> \sigma_t^2 & =\sigma_{[t]}^2+(t-[t])\left\{\omega+(\gamma-1) \sigma_{[t]}^2+\alpha \mathrm{IV}_{[t]}^2\right\}+\beta\left(\int_{[t]}^t \sigma_s \mathrm{~d} B_s\right)^2 \\
> \mathrm{IV}_{[t]}^2 & =\rho \mathrm{IV}_{[t]-1}^2+a h_{[t]+1}-\rho a h_{[t]}+b(1-\rho)+u_{[t]}
> \end{aligned}
> $$
> where $\mu_t$ is a predictable process that is known as a drift, $B_t$ is a standard Brownian motion with respect to a filtration $\mathcal{F}_t, \sigma_t^2$ is the instantaneous volatility process adapted to $\mathcal{F}_t,[t]$ denotes the integer part of $t, \mathrm{IV}_{[t]}$ is option-implied volatility at time $[t], h_{[t]+1}$ is the conditional variance of the daily return $X_{[t]+1}-X_{[t]}$, and $u_{[t]}$ is a sequence of IID normal random variables with a mean of 0 and a constant variance of $\sigma_u^2$.

> In this article we set $\mu_{t}=0$. 
---

The <u>log prices</u> $X_{t_{ij}}$ where $t_{ij}=i-1+\frac{j}{m}$, for $i=1,\dots,n$ and $j=1,\dots,m$. 

The <u>option-implied volatilities</u> $\mathrm{IV}^{2}_{t}$ for $t=1,\dots,n-1$.

$Z_i$ is the <u>low-frequency log returns</u> for $i=1,2,\dots n$, which is defined as 
$$
Z_n=X_n-X_{n-1}=\int_{n-1}^{n} \sigma_{t} \, \mathrm{d}B_{t}\qquad n\in \mathbb{N}
$$
The <u>conditional variance</u> of the daily return $Z_{n+1}$ at the integer time $n$ is 
$$
h_{n+1}=\mathbb{E}[Z_{n+1}^2|\mathcal{F}_n^{\mathrm{LF}}]
$$
where $\mathcal{F}^{\mathrm{LF}}_n=\sigma(X_n,\mathrm{IV}_n,X_{n-1},\mathrm{IV}_{n-1},\dots, X_0,\mathrm{IV}_{0})$. 

We have to set $\phi_0=(\omega_0,\beta_0,\gamma_0,\alpha_0,\rho_0,a_0,b_0,(\sigma^{2}_{u})_{0})^{\top}$ and $X_0$, $\sigma_0^2=Z_1^2$ and $\mathrm{IV}_{0}^2$.

The <u>high-frequency data</u> $Y_{t_{ij}}\coloneqq X_{t_{ij}}+\epsilon_{t_{ij}}$ where $\epsilon_{t_{ij}}\sim N(0,10^{-6})$. 

Denote $\theta=(\omega,\beta,\gamma,\alpha)^{\top}$, $\varphi=(\omega,\beta,\gamma,\alpha,\rho,a,b)^{\top}$, and $\phi=(\varphi^{\top},\sigma_{u}^2)^{\top}$.

To estimate $\mathrm{RV}_i$, the $i$ th period integrated volatility estimator is
$$
\mathrm{RV}_i=\sum_{k=1}^{[\sqrt{ m_i }]} a_k\mathrm{RV}_i^{K_k}+\zeta(\mathrm{RV}_i^{K_1}-\mathrm{RV}_i^{K_{\sqrt{ m_i }}})
$$
where
$$
\mathrm{RV}^{K}_i=\frac{1}{K}\sum_{r=K}^{m_i}[Y(t_{i,r})-Y(t_{i,r-K})]^2
$$
$$
a_k=\frac{12\left( k+\sqrt{ m_i } \right)\left( k-\frac{\sqrt{ m_i }}{2}-\frac{1}{2} \right)}{\sqrt{ m_i }(m_i-1)}
$$
$$
K_k=\sqrt{ m_i }+k \qquad \text{and} \qquad \zeta=\frac{2\sqrt{ m_i }(\sqrt{ m_i }+1)}{(m_i+1)(\sqrt{ m_i }-1)}
$$
The **quasimaximum likelihood estimator** is 
$$
\widetilde{L}_{m,n}^{\mathrm{GHO}}(\phi)=-\frac{1}{2n}\sum_{i=1}^{n} \left( \log g_i(\theta)+\frac{\mathrm{RV}_i}{g_i(\theta)} \right)-\frac{1}{2n}\sum_{j=1}^{n-1} \left( \log\sigma^{2}_{u}+\frac{(\mathrm{IV}_j^2-f_j(\varphi))^2}{\sigma^{2}_{u}} \right)
$$
where 
$$
f_j(\varphi)=\rho \mathrm{IV}^2_{j-1}+ag_{j+1}(\theta)-\rho ag_j(\theta)+b(1-\rho)
$$
Based on proposition 1, the integrated volatility over the $i$ th period
$$
\int_{i-1}^{i} \sigma_{t}^2 \, \mathrm{d}t =g_i(\theta_0)+D_i
$$
where 
$$
g_i(\theta)=\omega^{g}+\gamma g_{i-1}(\theta)+\beta^{g}Z_{n-1}^2+\eta^{g}\mathrm{IV}_{i-1}^2+\xi^{g}\mathrm{IV}^2_{i-2}
$$
and 
$$
\omega^{g}=\beta ^{-1}(e^{ \beta }-1)\omega,\qquad \beta^{g}=\beta ^{-1}(\gamma-1)(e^{ \beta }-1-\beta)+e^{ \beta }-1
$$
$$
\eta^{g}=\beta^{-2}(e^{ \beta }-1-\beta)\alpha,\qquad \xi^{g}=[\beta ^{-1}(e^{ \beta }-1)-\beta^{-2}(e^{ \beta }-1-\beta)]\alpha
$$
$$
D_i=2\int_{i-1}^{i} (e^{ (i-t)\beta }-1)\int_{i-1}^{t} \sigma_{s} \, \mathrm{d}B_{s} \sigma_{t} \, \mathrm{d}B_{t}
$$
$D_i$ is a martingale difference. 
$$
h_i=\mathbb{E}\left[ \left.\int_{i-1}^{i} \sigma_{t}^2 \, \mathrm{d}t\right|\mathcal{F}_{i-1} \right]=g_i(\theta)
$$

> In the simulation study, we set 
> $$\phi_0=\left(\omega_0, \beta_0, \gamma_0, \alpha_0, \rho_0, a_0, b_0,\left(\sigma_u^2\right)_0\right)^{\top}=(0.2,0.3,0.4,0.1,0.25,0.2,0.2,0.04)^{\top}$$
> And $X_0=0.7,\sigma_0^2=0.1$ and $\mathrm{IV}_{0}^2=0.4$. 

We take $n=10$, $m=80$. (use the 5-min data)

> [!remark] open problem
> We do not discuss the sample size needed to conduct the hypothesis test, and leave this as an open question for future research.
### Low-frequency model
The low-frequency model for $Z_n$, $h_n$ or $g_n$, and $\mathrm{IV}_{n}^2$ is
$$
\begin{aligned}
Z_n & =\sqrt{ h_n }z_n \\
h_n & =\omega^{g}+\gamma h_{n-1}+\beta^{g}Z_{n-1}^2+\eta^{g}\mathrm{IV}^2_{n-1}+\xi^{g}\mathrm{IV}_{n-2}^2 \\
\mathrm{IV}^2_{n-1} & =\rho \mathrm{IV}_{n-2}^2+ah_n-\rho ah_{n-1}+b(1-\rho)+u_{n-1}
\end{aligned}
$$



### Difference between $\mathrm{IV}^2_{t}$ and $h_{t+1}$

Although both $\mathrm{IV}_t^2$ and $h_{t+1}$ are conditional variances, they are quite different. $\mathrm{IV}_t^2$ is extracted from option data and reflects option investors' views on the future variance of the underlying security, while $h_{t+1}$ is extracted from historical data for the security and reflects the variance prediction based on a mathematical model.



## Analyze the error

To illustrate the accuracy of GARCH-Ito-IV model, we analyze the error and compare it with other models.

Mean absolute error (MAE), MSE, adjusted mean absolute percentage error (AMAPE), and logarithmic loss (LL) are given by
$$
\begin{array}{ll}
\mathrm{MAE}=\frac{1}{N} \sum_{i=1}^N\left|\mathrm{RV}_i-F_i\right|, & \mathrm{MSE}=\frac{1}{N} \sum_{i=1}^N\left(\mathrm{RV}_i-F_i\right)^2 \\
\mathrm{AMAPE}=\frac{1}{N} \sum_{i=1}^N\left|\frac{F_i-\mathrm{RV}_i}{F_i+\mathrm{RV}_i}\right|, \quad\quad  & \mathrm{LL}=\frac{1}{N} \sum_{i=1}^N\left(\log \left(F_i\right)-\log \left(\mathrm{RV}_i\right)\right)^2
\end{array}
$$







