# Unfortunately this code was fully written by Gemini due to a lack of time =( 
# Fortunately, this code is NOT a simulation, just a calculation function =)

import numpy as np
import pandas as pd

def allocate_phase_2(portfolio_2033_value, real_ytm=0.0244, hysa_real_yield=0.0125, annual_payment=50000):
    """
    Allocates the 2033 portfolio into:
    1. HYSA (covers 2033-2035 operating payments)
    2. US Treasury Bond Ladder (covers 2036-2042 operating payments)
    3. Facility Contribution & Flexibility Buffer
    """
    # 1. Exact PV of 2033-2035 payments (t = 0, 1, 2) funded via HYSA
    hysa_required = sum(annual_payment / ((1 + hysa_real_yield) ** t) for t in range(0, 3))
    
    # 2. Exact PV of 2036-2042 payments (t = 3..9) funded via 2036-2040 T-Bonds + 2040 rollover
    tbond_36_40 = sum(annual_payment / ((1 + real_ytm) ** t) for t in range(3, 8))
    tbond_41_42_rollover = sum(annual_payment / ((1 + hysa_real_yield) ** k) for k in [1, 2]) / ((1 + real_ytm) ** 7)
    tbond_required = tbond_36_40 + tbond_41_42_rollover
    
    total_reserve_needed = hysa_required + tbond_required
    surplus = max(0.0, portfolio_2033_value - total_reserve_needed)
    
    # Allocate 73% of post-reserve surplus to Facility Contribution, 27% to Flexibility Buffer
    facility_contribution = round(surplus * 0.73, 2)
    flexibility_buffer = round(surplus - facility_contribution, 2)
    
    return {
        "2033_Portfolio_Value": round(portfolio_2033_value, 2),
        "HYSA_Allocation (2033-2035)": round(hysa_required, 2),
        "TBond_Ladder_Allocation (2036-2042)": round(tbond_required, 2),
        "Total_Operating_Reserve": round(total_reserve_needed, 2),
        "Facility_Contribution": facility_contribution,
        "Flexibility_Buffer": flexibility_buffer
    }

# Run across Option I (70/30) P10, P50, and P90 outcomes from P1-sim.py
for label, val in [("10th Percentile", 492978.78), ("50th Percentile", 609712.83), ("90th Percentile", 777860.39)]:
    print(f"\n--- {label} ---")
    for k, v in allocate_phase_2(val).items():
        print(f"  {k}: ${v:,.2f}")
