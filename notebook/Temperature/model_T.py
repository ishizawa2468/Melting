import numpy as np
import matplotlib.pyplot as plt
import pymc3 as pm
import arviz as az

# piecewise function
def piecewise_linear(x, x1, x2, x3, a1, b1, a2, a3, a4):
    b2 = (a1 - a2) * x1 + b1  # Ensure continuity at x1
    b3 = (a2 - a3) * x2 + b2  # Ensure continuity at x2
    b4 = (a3 - a4) * x3 + b3  # Ensure continuity at x3
    condlist = [x < x1, (x >= x1) & (x < x2), (x >= x2) & (x <= x3), x > x3]
    funclist = [lambda x: a1 * x + b1,
                lambda x: a2 * x + b2,
                lambda x: a3 * x + b3,
                lambda x: a4 * x + b4]
    return np.piecewise(x, condlist, funclist)

# Bayesian fitting using PyMC3
x_data = T_seri.index.to_numpy()
y_data = T_seri.values

with pm.Model() as model:
    # Priors for change points
    x1 = pm.Uniform('x1', lower=350, upper=450)
    x2 = pm.Uniform('x2', lower=350, upper=450)
    x3 = pm.Uniform('x3', lower=450, upper=650)

    # Priors for slopes and intercept
    a1 = pm.Normal('a1', mu=1, sigma=5)
    b1 = pm.Normal('b1', mu=0, sigma=1000)
    a2 = pm.Normal('a2', mu=1, sigma=5)
    a3 = pm.Normal('a3', mu=1, sigma=5)
    a4 = pm.Normal('a4', mu=1, sigma=5)

    # Deterministic bias terms to ensure continuity
    b2 = (a1 - a2) * x1 + b1
    b3 = (a2 - a3) * x2 + b2
    b4 = (a3 - a4) * x3 + b3

    # Piecewise linear model
    mu = piecewise_linear(x_data, x1, x2, x3, a1, b1, a2, a3, a4)

    # Likelihood
    sigma = pm.HalfNormal('sigma', sigma=1000)
    y_obs = pm.Normal('y_obs', mu=mu, sigma=sigma, observed=y_data)

    # Sampling
    trace = pm.sample(2000, return_inferencedata=False)

# Plot the original data
plt.scatter(x_data, y_data, label='Original Data', s=10)

# Plot the fitted function using the mean of the posterior samples
x1_opt = trace['x1'].mean()
x2_opt = trace['x2'].mean()
x3_opt = trace['x3'].mean()
a1_opt = trace['a1'].mean()
b1_opt = trace['b1'].mean()
a2_opt = trace['a2'].mean()
a3_opt = trace['a3'].mean()
a4_opt = trace['a4'].mean()

y_fit = piecewise_linear(x_data, x1_opt, x2_opt, x3_opt, a1_opt, b1_opt, a2_opt, a3_opt, a4_opt)
plt.plot(x_data, y_fit, color='red', label='Fitted function')

plt.xlabel('x')
plt.ylabel('y')
plt.legend()
plt.show()

# Plot posterior distributions
az.plot_trace(trace)
plt.show()