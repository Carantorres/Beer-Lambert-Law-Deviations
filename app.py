import streamlit as st
import numpy as np
import plotly.graph_objects as go

# --- Page Config ---
st.set_page_config(page_title="Beer's Law Deviations", layout="wide")

st.title("Beer-Lambert Law Deviations")
st.markdown("### A Visual Guide to Deviation Factors")
st.latex(r"A = \epsilon b c")

# --- Sidebar Controls ---
st.sidebar.header("Instrument & Sample Setup")
max_conc = st.sidebar.slider("Max Concentration (mM)", 20, 150, 100, 5)
stray_pct = st.sidebar.slider("Stray Light (%)", 0.0, 5.0, 0.5, 0.1)
chem_dev = st.sidebar.slider("Chemical Effect Factor", 0.0000, 0.0100, 0.0020, 0.0005, format="%.4f")
poly_factor = st.sidebar.slider("Polychromatic (Δε factor)", 0.00, 0.90, 0.50, 0.05)

st.sidebar.markdown("---")
show_combined = st.sidebar.toggle("SHOW COMBINED EFFECTS", value=True)

# --- Math Calculations ---
c = np.arange(0, max_conc + 0.5, 0.5)
eps_path = 0.05
Is = stray_pct / 100.0
eps1 = eps_path
eps2 = eps_path * (1 - poly_factor)

# Ideal
A_ideal = eps_path * c

# Stray Only
T_ideal = 10**(-A_ideal)
A_stray = -np.log10((T_ideal + Is) / (1 + Is))

# Chemical Only
A_chem = A_ideal * (1 - chem_dev * c)

# Polychromatic Only
T1_poly = 10**(-(eps1 * c))
T2_poly = 10**(-(eps2 * c))
A_poly = -np.log10((T1_poly + T2_poly) / 2.0)

# Combined Effects
A_ch1_comb = (eps1 * c) * (1 - chem_dev * c)
A_ch2_comb = (eps2 * c) * (1 - chem_dev * c)
T1_comb = 10**(-A_ch1_comb)
T2_comb = 10**(-A_ch2_comb)
T_mixed_comb = (T1_comb + T2_comb) / 2.0
A_combined = -np.log10((T_mixed_comb + Is) / (1 + Is))

# --- Plotly Graph ---
fig = go.Figure()

fig.add_trace(go.Scatter(x=c, y=A_ideal, mode='lines', name="Ideal (Linear)", line=dict(dash='dash', color='#2c3e50', width=2.5)))
fig.add_trace(go.Scatter(x=c, y=A_stray, mode='lines', name='Stray Light Only', line=dict(color='#e74c3c', width=2, dash='dot')))
fig.add_trace(go.Scatter(x=c, y=A_chem, mode='lines', name='Chemical Only', line=dict(color='#3498db', width=2, dash='dot')))
fig.add_trace(go.Scatter(x=c, y=A_poly, mode='lines', name='Polychromatic Only', line=dict(color='#27ae60', width=2, dash='dot')))

if show_combined:
    fig.add_trace(go.Scatter(x=c, y=A_combined, mode='lines', name='<b>COMBINED EFFECTS</b>', line=dict(color='#8e44ad', width=5)))

fig.update_layout(
    xaxis_title='Concentration (mM)',
    yaxis_title='Measured Absorbance (A)',
    yaxis_range=[0, 3.5],
    height=600,
    legend=dict(x=0.02, y=0.98, bgcolor='rgba(255,255,255,0.9)', bordercolor='#e1e8ed', borderwidth=1),
    margin=dict(t=10, b=50, l=10, r=10)
)

# Display graph in Streamlit
st.plotly_chart(fig, use_container_width=True)