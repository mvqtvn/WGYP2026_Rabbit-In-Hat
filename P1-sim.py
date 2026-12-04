import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import scipy.stats as stats
from IPython.display import display

# extracted from spreadsheet of US TBonds
tbond_cost = 88 * 1017.53
profit = 8187.85
tbond_real_present_value = tbond_cost + profit
real_ytm = 2.44/100

# calculated from table of portfolio allocation i final report
voo_start = 119778.10
satellite_start = 90643.72
equity_total_start = voo_start + satellite_start

injection_2028 = 150000

# Core ETFs
core_expected_return = 4.56/100
core_volatility = 6.69/100
# Satellite ETFs
satellite_expected_return = 10.13/100
satellite_volatility = 20.24/100

# Monte Carlo simulation 10000x
np.random.seed(2026)
n_sims = 10000

def monte_carlo(injection_voo_percentage, injection_sat_percentage):
    portfolio_value_2031 = []
    portfolio_value_2033 = []

    for _ in range(n_sims):
        # starting at 70-30 allocation 
        voo_val = voo_start
        sat_val = satellite_start

        # (2027-2030) during active TBond years
        for yr in [2027, 2028, 2029, 2030]:
            # 2028 injection
            if yr == 2028:
                voo_val += injection_2028 * injection_voo_percentage
                sat_val += injection_2028 * injection_sat_percentage
            
            # 'random' annual return for ETFs
            voo_val = voo_val * (1 + np.random.normal(core_expected_return, core_volatility))
            sat_val = sat_val * (1 + np.random.normal(satellite_expected_return, satellite_volatility))

        # (2031) TBond matures / portfolio presented to cosponsors
        total_2031 = voo_val + sat_val + tbond_real_present_value
        portfolio_value_2031.append(total_2031)

        # (2031-2033)
        safe_cash_tbonds = tbond_real_present_value
        for yr in [2031, 2032]:
            voo_val = voo_val * (1 + np.random.normal(core_expected_return, core_volatility))
            sat_val = sat_val * (1 + np.random.normal(satellite_expected_return, satellite_volatility))
            # cash from TBonds after maturity over 2 years (2032 and 2033)
            safe_cash_tbonds = safe_cash_tbonds * (1 + real_ytm)

        total_2033 = voo_val + sat_val + safe_cash_tbonds
        portfolio_value_2033.append(total_2033)

    # Calculate probability once after all simulations complete
    arr_2033 = np.array(portfolio_value_2033)
    prob_500k_2033 = np.mean(arr_2033 >= 500000) * 100

    return {'arr_2031': np.array(portfolio_value_2031), 'arr_2033': arr_2033, 'prob_500k_2033': prob_500k_2033}

# Generate simulation results for all allocation options A through L
results = {
    "Option A (Current)": monte_carlo(0.7, 0.3),
    "Option B (0/100)": monte_carlo(0.0, 1.0),
    "Option C (10/90)": monte_carlo(0.1, 0.9),
    "Option D (20/80)": monte_carlo(0.2, 0.8),
    "Option E (30/70)": monte_carlo(0.3, 0.7),
    "Option F (40/60)": monte_carlo(0.4, 0.6),
    "Option G (50/50)": monte_carlo(0.5, 0.5),
    "Option H (60/40)": monte_carlo(0.6, 0.4),
    "Option I (70/30)": monte_carlo(0.7, 0.3),
    "Option J (80/20)": monte_carlo(0.8, 0.2),
    "Option K (90/10)": monte_carlo(0.9, 0.1),
    "Option L (100/0)": monte_carlo(1.0, 0.0),
}

table_rows_2031 = []
table_rows_2033 = []
best_return_option = None
max_p50_2033 = -1
best_prob_option = None
max_prob_500k_2033 = -1

for name, data in results.items():
    p10_31, p50_31, p90_31 = np.percentile(data['arr_2031'], [10, 50, 90])
    p10_33, p50_33, p90_33 = np.percentile(data['arr_2033'], [10, 50, 90])
    prob_500k = data['prob_500k_2033']

    table_rows_2031.append({
        'Option (Core-Satellite)': name,
        'P10': p10_31,
        'P50 (Median)': p50_31,
        'P90': p90_31,
    })

    table_rows_2033.append({
        'Option (Core-Satellite)': name,
        'P10': p10_33,
        'P50 (Median)': p50_33,
        'P90': p90_33,
        'P10-P90 Spread': f'${p90_33-p10_33:,.0f}',
        'Probability >= $500k': prob_500k,
    })

    if p50_33 > max_p50_2033:
        max_p50_2033 = p50_33
        best_return_option = name

    if prob_500k > max_prob_500k_2033:
        max_prob_500k_2033 = prob_500k
        best_prob_option = name

table_2031 = pd.DataFrame(table_rows_2031).set_index('Option (Core-Satellite)')
table_2033 = pd.DataFrame(table_rows_2033).set_index('Option (Core-Satellite)')

print("\n2031 Portfolio Value")
print(table_2031.to_string(formatters={
    'P10': lambda value: f'${value:,.0f}',
    'P50 (Median)': lambda value: f'${value:,.0f}',
    'P90': lambda value: f'${value:,.0f}',
}))

print("\n2033 Portfolio Value")
print(table_2033.to_string(formatters={
    'P10': lambda value: f'${value:,.0f}',
    'P50 (Median)': lambda value: f'${value:,.0f}',
    'P90': lambda value: f'${value:,.0f}',
    'Probability >= $500k': lambda value: f'{value:.2f}%',
}))

print(f"\nHighest 2033 Median P50: {best_return_option}")
print(f"Best Probability of Reaching $500k: {best_prob_option}")

final_option = "Option I (70/30)" 

# Extract 2031 and 2033 data for the winning strategy and convert to thousands
data_2031 = results[final_option]['arr_2031'] / 1000
data_2033 = results[final_option]['arr_2033'] / 1000

# Create the figure
fig, ax = plt.subplots(figsize=(12, 6))

# Define colors for 2031 and 2033
color_2031 = 'blue' 
color_2033 = 'orange' 

# Generate smooth x-axis ranges for KDE curves
x_min = min(data_2031.min(), data_2033.min())
x_max = max(data_2031.max(), data_2033.max())
x_vals = np.linspace(x_min, x_max, 500)

# 1. Plot Histograms (density=True ensures y-axis is Probability Density so area = 1)
ax.hist(data_2031, bins=50, density=True, alpha=0.25, color=color_2031, label='2031 Histogram')
ax.hist(data_2033, bins=50, density=True, alpha=0.25, color=color_2033, label='2033 Histogram')

# 2. Plot KDE Curves using scipy.stats.gaussian_kde
kde_2031 = stats.gaussian_kde(data_2031)
kde_2033 = stats.gaussian_kde(data_2033)
ax.plot(x_vals, kde_2031(x_vals), color=color_2031, lw=2.5, label='2031 KDE Curve')
ax.plot(x_vals, kde_2033(x_vals), color=color_2033, lw=2.5, label='2033 KDE Curve')

# 3. Calculate and plot vertical lines for P10, P50, and P90 percentiles
percentiles = [10, 50, 90]
line_styles = {10: ':', 50: '--', 90: '-.'}

for p in percentiles:
    val_31 = np.percentile(data_2031, p)
    val_33 = np.percentile(data_2033, p)
    
    ax.axvline(val_31, color=color_2031, linestyle=line_styles[p], lw=1.8, 
               label=f'2031 P{p}: ${val_31:,.1f}k')
    ax.axvline(val_33, color=color_2033, linestyle=line_styles[p], lw=1.8, 
               label=f'2033 P{p}: ${val_33:,.1f}k')

# Formatting & Labels
ax.set_title(f'Portfolio Value Distribution (2031 vs. 2033) — {final_option}', fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Portfolio Value ($ in Thousands)', fontsize=12)
ax.set_ylabel('Probability Density', fontsize=12)
ax.grid(True, linestyle='--', alpha=0.35)

# Place legend cleanly outside or in upper right
ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', frameon=True, fontsize=9.5)

plt.tight_layout()
plt.show()