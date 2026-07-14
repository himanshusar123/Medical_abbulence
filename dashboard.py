# dashboard.py

import streamlit as pd_streamlit # standard streamlit import is usually 'st', let's use 'st'
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import time
from datetime import datetime
import os

# Set page config
st.set_page_config(
    page_title="MediTrack | Real-Time Ambulance Monitoring",
    page_icon="🚑",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium UI Styling
st.markdown("""
<style>
    /* Main container background */
    .main {
        background-color: #0e1117;
        color: #ffffff;
        font-family: 'Inter', sans-serif;
    }
    
    /* Header title styling */
    .title-container {
        background: linear-gradient(135deg, #FF4B4B 0%, #8A0000 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(255, 75, 75, 0.25);
    }
    .title-text {
        font-size: 2.5rem;
        font-weight: 800;
        color: white;
        margin: 0;
    }
    .subtitle-text {
        font-size: 1.1rem;
        color: #ffcccc;
        margin-top: 0.5rem;
    }
    
    /* Glassmorphic metric cards */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        transition: transform 0.2s ease-in-out;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        border-color: rgba(255, 75, 75, 0.4);
    }
    
    /* Custom style for tables */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Pulsing status dot */
    .status-dot {
        height: 10px;
        width: 10px;
        background-color: #00ff66;
        border-radius: 50%;
        display: inline-block;
        box-shadow: 0 0 10px #00ff66;
        animation: pulse 1.5s infinite;
        margin-right: 8px;
    }
    @keyframes pulse {
        0% { transform: scale(0.9); opacity: 0.7; }
        50% { transform: scale(1.1); opacity: 1; }
        100% { transform: scale(0.9); opacity: 0.7; }
    }
</style>
""", unsafe_allow_html=True)

# Database path
DB_PATH = "data/meditrack.db"

def get_data():
    if not os.path.exists(DB_PATH):
        return pd.DataFrame()
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM ambulance_events ORDER BY timestamp DESC", conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error reading database: {e}")
        return pd.DataFrame()

# Sidebar Setup
st.sidebar.markdown("## ⚙️ Control Panel")
refresh_interval = st.sidebar.slider("Refresh Interval (seconds)", 1, 10, 2)

# Connection Status
st.sidebar.markdown("### 📡 System Status")
if os.path.exists(DB_PATH):
    st.sidebar.markdown(
        '<div style="display: flex; align-items: center;"><span class="status-dot"></span>'
        '<span style="color: #00ff66; font-weight: bold;">SQLite Connected</span></div>',
        unsafe_allow_html=True
    )
else:
    st.sidebar.markdown(
        '<div style="display: flex; align-items: center;"><span class="status-dot" style="background-color: #ff3333; box-shadow: 0 0 10px #ff3333;"></span>'
        '<span style="color: #ff3333; font-weight: bold;">No Database Found</span></div>',
        unsafe_allow_html=True
    )

# Title Header
st.markdown("""
    <div class="title-container">
        <h1 class="title-text">MediTrack Emergency Operations Center</h1>
        <p class="subtitle-text">Real-time Kafka streaming analytics for nationwide ambulance monitoring</p>
    </div>
""", unsafe_allow_html=True)

# Load data
df = get_data()

if df.empty:
    st.info("🚑 **Waiting for live stream data...** Please start the Kafka Consumer and Producer to stream events.")
    
    # Simple manual reload button when no data
    if st.button("Check Database Again"):
        st.rerun()
        
    time.sleep(refresh_interval)
    st.rerun()
else:
    # Sidebar Filters
    st.sidebar.markdown("### 🔍 Filters")
    
    # 1. City Filter
    all_cities = sorted(df['pickup_city'].unique().tolist())
    selected_cities = st.sidebar.multiselect("Select Cities", all_cities, default=all_cities)
    
    # 2. Priority Filter
    all_priorities = sorted(df['patient_priority'].unique().tolist())
    selected_priorities = st.sidebar.multiselect("Select Patient Priorities", all_priorities, default=all_priorities)
    
    # 3. Status Filter
    all_statuses = sorted(df['status'].unique().tolist())
    selected_statuses = st.sidebar.multiselect("Select Ambulance Statuses", all_statuses, default=all_statuses)
    
    # Apply Filters to dataframe
    filtered_df = df[
        df['pickup_city'].isin(selected_cities) &
        df['patient_priority'].isin(selected_priorities) &
        df['status'].isin(selected_statuses)
    ]
    
    if filtered_df.empty:
        st.warning("⚠️ No data matches the selected filters. Change filters in the sidebar.")
    else:
        # KPI Row
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        
        # 1. Total Cases
        total_cases = len(filtered_df)
        kpi1.metric(
            label="🚑 Total Cases",
            value=f"{total_cases:,}",
            help="Total number of ambulance dispatches matching filters"
        )
        
        # 2. Critical Patients
        critical_count = len(filtered_df[filtered_df['patient_priority'] == 'Critical'])
        kpi2.metric(
            label="🚨 Critical Patients",
            value=f"{critical_count:,}",
            help="Number of cases with Critical priority"
        )
        
        # 3. Average ETA
        avg_eta = filtered_df['eta_minutes'].mean()
        kpi3.metric(
            label="⏱️ Average ETA",
            value=f"{avg_eta:.1f} mins",
            help="Average estimated time of arrival at destination hospital"
        )
        
        # 4. Active Ambulances
        # Active are those that haven't reached the hospital yet
        active_amb_count = filtered_df[filtered_df['status'] != 'Reached Hospital']['ambulance_id'].nunique()
        kpi4.metric(
            label="📡 Active Ambulances",
            value=f"{active_amb_count:,}",
            help="Unique active ambulances in transit (On Route / Picked Patient)"
        )
        
        st.markdown("---")
        
        # Charts Row
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            st.markdown("### 📍 Cases by City")
            city_counts = filtered_df['pickup_city'].value_counts().reset_index()
            city_counts.columns = ['City', 'Count']
            
            fig_city = px.bar(
                city_counts,
                x='Count',
                y='City',
                orientation='h',
                color='Count',
                color_continuous_scale='Reds',
                labels={'Count': 'Dispatches', 'City': 'City'},
                template='plotly_dark'
            )
            fig_city.update_layout(
                margin=dict(l=20, r=20, t=20, b=20),
                height=300,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                coloraxis_showscale=False
            )
            st.plotly_chart(fig_city, use_container_width=True)
            
        with chart_col2:
            st.markdown("### 🏥 Hospital Load Distribution")
            hosp_counts = filtered_df['destination_hospital'].value_counts().reset_index()
            hosp_counts.columns = ['Hospital', 'Count']
            
            fig_hosp = px.pie(
                hosp_counts,
                values='Count',
                names='Hospital',
                color_discrete_sequence=px.colors.sequential.RdBu_r,
                hole=0.4,
                template='plotly_dark'
            )
            fig_hosp.update_layout(
                margin=dict(l=20, r=20, t=20, b=20),
                height=300,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_hosp, use_container_width=True)
            
        st.markdown("---")
        
        # Live Table Section
        st.markdown("### 📋 Live Emergency Event Stream (Latest 15 Events)")
        
        # Format and style the display table
        display_cols = [
            'timestamp', 'ambulance_id', 'driver_name', 'patient_priority', 
            'pickup_city', 'destination_hospital', 'status', 'distance_km', 'eta_minutes'
        ]
        table_df = filtered_df[display_cols].head(15).copy()
        table_df.columns = [
            'Timestamp', 'Ambulance ID', 'Driver Name', 'Priority', 
            'City', 'Hospital', 'Status', 'Distance (km)', 'ETA (mins)'
        ]
        
        # Function to apply styling based on priority
        def style_priority(val):
            if val == 'Critical':
                return 'color: #ff3333; font-weight: bold; background-color: rgba(255, 51, 51, 0.05);'
            elif val == 'High':
                return 'color: #ff9933; font-weight: bold;'
            elif val == 'Medium':
                return 'color: #ffff33;'
            return 'color: #33ccff;'
            
        styled_table = table_df.style.map(style_priority, subset=['Priority'])
        st.dataframe(styled_table, use_container_width=True, hide_index=True)
        
    # Auto refresh logic
    time.sleep(refresh_interval)
    st.rerun()
