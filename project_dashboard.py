"""Streamlit dashboard for the Module 4 Project Evaluation Model.
All dollar values are in millions of dollars.
"""

import numpy as np
import pandas as pd
import numpy_financial as npf
import streamlit as st


def evaluate_project(
    initial_sales=1000,
    growth_rate=0.075,
    term=6,
    capex=750,
    gross_margin=0.40,
    annual_opex=200,
    sales_threshold=1250,
    extra_opex_rate=0.10,
    nwc_rate=0.10,
    tax_rate=0.21,
    discount_rate=0.155,
    required_payback=3.0,
):
    """Create the cash-flow schedule and calculate NPV, IRR, and payback."""

    years = np.arange(term + 1) 

    revenue = np.array(
        [0] # revenue is 0 in period 0
        + [
            initial_sales * (1 + growth_rate) ** (year - 1)
            for year in range(1, term + 1)
        ]
    )

    gross_profit = revenue * gross_margin
    base_opex = np.array([0] + [annual_opex] * term) # period 0 has no operating expense

    extra_opex = np.array(
        [0]
        + [
            annual_opex * extra_opex_rate
            if sales > sales_threshold # if sales exceed threshold, addl opex is charged
            else 0
            for sales in revenue[1:]
        ]
    )

    depreciation = np.array([0] + [capex / term] * term) 
    ebit = gross_profit - base_opex - extra_opex - depreciation
    taxes = ebit * tax_rate
    nopat = ebit - taxes

    capex_cash_flow = np.array([-capex] + [0] * term) # capex charged in period 0

    # working capital is invested before period 1 and recovered in the last year.
    change_in_nwc = np.zeros(term + 1)
    change_in_nwc[0] = -nwc_rate * revenue[1] # at period 0, the company must invest working capital to support period 1 revenue

    # as revenue grows, the company needs addl working capital
    for year in range(1, term):
        change_in_nwc[year] = -nwc_rate * (
            revenue[year + 1] - revenue[year]
        )

    # at end of project, all working capital is recovered
    change_in_nwc[term] = nwc_rate * revenue[term]

    free_cash_flow = (
        nopat + depreciation + capex_cash_flow + change_in_nwc
    )
    cumulative_fcf = np.cumsum(free_cash_flow)

    npv = npf.npv(discount_rate, free_cash_flow)
    irr = npf.irr(free_cash_flow)

    payback_period = None
    for year in range(1, term + 1):
        if cumulative_fcf[year] >= 0: # finds when the cumulative FCF becomes positive
            unrecovered_amount = abs(cumulative_fcf[year - 1])
            payback_period = (
                year - 1
                + unrecovered_amount / free_cash_flow[year]
            )
            break

    schedule = pd.DataFrame(
        {
            "Year": years,
            "Revenue": revenue,
            "Gross Profit": gross_profit,
            "Base Opex": base_opex,
            "Additional Opex": extra_opex,
            "Depreciation": depreciation,
            "EBIT": ebit,
            "Taxes": taxes,
            "NOPAT": nopat,
            "Add Back Depreciation": depreciation,
            "Capex Cash Flow": capex_cash_flow,
            "Change in NWC": change_in_nwc,
            "Free Cash Flow": free_cash_flow,
            "Cumulative FCF": cumulative_fcf,
        }
    )

    results = {
        "NPV": npv,
        "IRR": irr,
        "Payback Period": payback_period,
        "NPV Decision": "GO" if npv > 0 else "NO-GO",
        "IRR Decision": (
            "GO"
            if np.isfinite(irr) and irr > discount_rate
            else "NO-GO"
        ),
        "Payback Decision": (
            "GO"
            if payback_period is not None
            and payback_period < required_payback
            else "NO-GO"
        ),
    }

    return schedule, results


# ---------------------------------------------------------------------------
# STREAMLIT DASHBOARD
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Project Evaluation Dashboard",
    layout="wide",
)

st.title("Project Evaluation Dashboard")
st.write(
    "Change the assumptions in the sidebar to evaluate the project's "
    "cash flows, NPV, IRR, and payback period."
)
st.caption("All dollar amounts are shown in millions.")


# Sidebar inputs
st.sidebar.header("Project Assumptions")

initial_sales = st.sidebar.number_input(
    "Initial sales ($M)", min_value=0.0, value=1000.0, step=50.0
)
growth_rate = st.sidebar.number_input(
    "Annual sales growth (%)", value=7.5, step=0.5
) / 100
term = st.sidebar.number_input(
    "Project term (years)", min_value=1, value=6, step=1
)
capex = st.sidebar.number_input(
    "Initial capital expenditure ($M)", min_value=0.0, value=750.0, step=25.0
)
gross_margin = st.sidebar.number_input(
    "Gross margin (%)", min_value=0.0, max_value=100.0, value=40.0, step=1.0
) / 100
annual_opex = st.sidebar.number_input(
    "Annual operating expenses ($M)", min_value=0.0, value=200.0, step=10.0
)
sales_threshold = st.sidebar.number_input(
    "Sales threshold for extra opex ($M)",
    min_value=0.0,
    value=1250.0,
    step=50.0,
)
extra_opex_rate = st.sidebar.number_input(
    "Extra opex (% of original opex)",
    min_value=0.0,
    value=10.0,
    step=1.0,
) / 100
nwc_rate = st.sidebar.number_input(
    "Net working capital (% of sales)",
    min_value=0.0,
    value=10.0,
    step=1.0,
) / 100
tax_rate = st.sidebar.number_input(
    "Corporate tax rate (%)", min_value=0.0, max_value=100.0, value=21.0, step=1.0
) / 100
discount_rate = st.sidebar.number_input(
    "Discount rate / WACC (%)", min_value=0.0, value=15.5, step=0.5
) / 100
required_payback = st.sidebar.number_input(
    "Required payback period (years)", min_value=0.1, value=3.0, step=0.5
)


# Run the model using the sidebar assumptions
schedule, results = evaluate_project(
    initial_sales=initial_sales,
    growth_rate=growth_rate,
    term=int(term),
    capex=capex,
    gross_margin=gross_margin,
    annual_opex=annual_opex,
    sales_threshold=sales_threshold,
    extra_opex_rate=extra_opex_rate,
    nwc_rate=nwc_rate,
    tax_rate=tax_rate,
    discount_rate=discount_rate,
    required_payback=required_payback,
)


# Headline project metrics
st.subheader("Project Evaluation Results")

npv_column, irr_column, payback_column = st.columns(3)

npv_column.metric(
    "Net Present Value",
    f"${results['NPV']:,.2f}M",
)

irr_text = (
    f"{results['IRR']:.2%}"
    if np.isfinite(results["IRR"])
    else "Not available"
)
irr_column.metric("Internal Rate of Return", irr_text)

payback_text = (
    f"{results['Payback Period']:.2f} years"
    if results["Payback Period"] is not None
    else "Not recovered"
)
payback_column.metric("Payback Period", payback_text)


# Recommendation for each evaluation method
st.subheader("Recommendations")

recommendation_columns = st.columns(3)

with recommendation_columns[0]:
    if results["NPV Decision"] == "GO":
        st.success("NPV: GO - The project creates value because NPV is positive.")
    else:
        st.error("NPV: NO-GO - The project destroys value because NPV is negative.")

with recommendation_columns[1]:
    if results["IRR Decision"] == "GO":
        st.success("IRR: GO - The IRR is greater than the company's WACC.")
    else:
        st.error("IRR: NO-GO - The IRR does not exceed the company's WACC.")

with recommendation_columns[2]:
    if results["Payback Decision"] == "GO":
        st.success("Payback: GO - The project pays back within the required period.")
    else:
        st.error("Payback: NO-GO - The project does not pay back within the required period.")


# Pro forma schedule
st.subheader("Pro Forma Cash Flows")
st.write(
    "The table begins at Year 0 so the initial capital expenditure and working "
    "capital investment are included."
)

display_schedule = schedule.set_index("Year")

st.dataframe(
    display_schedule.style.format("${:,.2f}"),
    width="stretch",
)


# Simple visual of annual free cash flow
st.subheader("Free Cash Flow by Year")
st.bar_chart(schedule.set_index("Year")["Free Cash Flow"])


# Overall interpretation
st.subheader("Overall Interpretation")

if results["NPV Decision"] == "GO" and results["IRR Decision"] == "GO":
    if results["Payback Decision"] == "GO":
        st.success(
            "Overall recommendation: GO. NPV, IRR, and payback all support the project."
        )
    else:
        st.warning(
            "Overall recommendation: GO based on NPV and IRR, but management should "
            "recognize that the project does not satisfy the required payback period."
        )
else:
    st.error(
        "Overall recommendation: NO-GO. The project does not pass both of the "
        "value-based NPV and IRR tests."
    )
