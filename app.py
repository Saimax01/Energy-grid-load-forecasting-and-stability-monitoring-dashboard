import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import joblib

# -----------------------------
# 1️⃣ Load Model
# -----------------------------
try:
    model = joblib.load(r"C:\Users\91939\Desktop\Energy_Project\energy_model.pkl")
except FileNotFoundError:
    st.error("⚠️ Model file 'energy_model.pkl' not found. Please check the path.")
    st.stop()

# -----------------------------
# 2️⃣ Define Features
# -----------------------------
features = [
    'Voltage (V)',
    'Current (A)',
    'Reactive Power (kVAR)',
    'Power Factor',
    'Solar Power (kW)',
    'Wind Power (kW)',
    'Grid Supply (kW)',
    'Voltage Fluctuation (%)',
    'Temperature (°C)',
    'Humidity (%)',
    'Electricity Price (USD/kWh)'
]

# -----------------------------
# 3️⃣ Streamlit Page Config
# -----------------------------
st.set_page_config(layout="wide", page_title="Energy Grid Dashboard")
st.title("⚡ Energy Grid Forecasting & Stability Monitoring")

# -----------------------------
# 4️⃣ Sidebar Inputs for Live Prediction
# -----------------------------
st.sidebar.header("Enter Parameters for Prediction")
input_data = {}
for col in features:
    input_data[col] = [st.sidebar.number_input(f"{col}", value=0.0)]

input_df = pd.DataFrame(input_data)

# Fill missing features automatically
for col in features:
    if col not in input_df.columns:
        input_df[col] = 0
input_df = input_df[features]

# -----------------------------
# 5️⃣ Predict Current Load
# -----------------------------
predicted_load = model.predict(input_df)[0]

# -----------------------------
# 6️⃣ Predict Trend for Next Few Hours (simulate) 
# -----------------------------
# For demo, assume small variation around current input
# Predict Trend for Next Few Hours
future_hours = 6

# Repeat the first row future_hours times
trend_data = pd.concat([input_df]*future_hours, ignore_index=True)

# Add Hour column
trend_data['Hour'] = np.arange(1, future_hours + 1)

# Predict load
trend_data['Predicted Load (kW)'] = model.predict(trend_data[features]) + np.random.uniform(-0.5, 0.5, future_hours)
# 7️⃣ KPI Section
# -----------------------------
st.subheader("⚡ Key Metrics")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Voltage (V)", f"{input_df['Voltage (V)'].values[0]:.2f}")
col2.metric("Current (A)", f"{input_df['Current (A)'].values[0]:.2f}")
col3.metric("Power Factor", f"{input_df['Power Factor'].values[0]:.2f}")
col4.metric("Predicted Load (kW)", f"{predicted_load:.2f}")

# -----------------------------
# 8️⃣ Column Charts Section
# -----------------------------
st.subheader("Power Generation Overview")
col1, col2, col3 = st.columns(3)

fig_solar = px.bar(input_df, x=input_df.index, y='Solar Power (kW)', title="Solar Power")
col1.plotly_chart(fig_solar, use_container_width=True)

fig_wind = px.bar(input_df, x=input_df.index, y='Wind Power (kW)', title="Wind Power")
col2.plotly_chart(fig_wind, use_container_width=True)

fig_grid = px.bar(input_df, x=input_df.index, y='Grid Supply (kW)', title="Grid Supply")
col3.plotly_chart(fig_grid, use_container_width=True)

# -----------------------------
# 9️⃣ Line Graphs Section
# -----------------------------
st.subheader("Trends & Monitoring")
col1, col2, col3 = st.columns(3)

fig_voltage = px.line(input_df, y='Voltage (V)', title="Voltage Trend")
col1.plotly_chart(fig_voltage, use_container_width=True)

fig_current = px.line(input_df, y='Current (A)', title="Current Trend")
col2.plotly_chart(fig_current, use_container_width=True)

fig_temp = px.line(input_df, y='Temperature (°C)', title="Temperature Trend")
col3.plotly_chart(fig_temp, use_container_width=True)

# -----------------------------
# 10️⃣ Predicted Load Trend Graph
# -----------------------------
st.subheader("📈 Predicted Load Trend for Next Few Hours")
fig_trend = px.line(trend_data, x='Hour', y='Predicted Load (kW)', markers=True)
fig_trend.update_layout(yaxis_title="Load (kW)", xaxis_title="Hour", title="Load Prediction Trend")
st.plotly_chart(fig_trend, use_container_width=True)

# -----------------------------
# 11️⃣ Alerts Section
# -----------------------------
st.subheader("⚠️ Risk Alerts")
vol_fluct = input_df['Voltage Fluctuation (%)'].values[0]
if vol_fluct > 1.5:
    st.error(f"High Voltage Fluctuation: {vol_fluct:.2f}%")
else:
    st.success(f"Voltage Fluctuation is Normal: {vol_fluct:.2f}%")

# -----------------------------
# 12️⃣ Optional: Show Input Data
# -----------------------------
with st.expander("Show Input Data"):
    st.dataframe(input_df)