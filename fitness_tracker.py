import streamlit as st
import json
import os
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import random

# Page configuration
st.set_page_config(
    page_title="Fitness Tracker",
    page_icon="🏋️",
    layout="wide"
)

# Custom CSS - DARK THEME WITH WHITE TEXT
st.markdown("""
    <style>
    /* Main background */
    .stApp {
        background-color: #0e1117 !important;
    }
    
    /* All text white */
    .stApp, .stApp * {
        color: #FFFFFF !important;
    }
    
    /* Sidebar */
    .stSidebar {
        background-color: #1e1e1e !important;
    }
    .stSidebar * {
        color: #FFFFFF !important;
    }
    
    /* Input fields */
    .stTextInput input, .stTextArea textarea, .stSelectbox select, .stNumberInput input {
        color: #FFFFFF !important;
        background-color: #2d2d2d !important;
    }
    
    /* Buttons */
    .stButton button {
        color: #FFFFFF !important;
        background-color: #4CAF50 !important;
        border: none !important;
    }
    .stButton button:hover {
        background-color: #66bb6a !important;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #FFFFFF !important;
    }
    
    /* Metric cards */
    .metric-card {
        background-color: #2d2d2d !important;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        border: 2px solid #4CAF50;
    }
    .metric-card h3, .metric-card h2 {
        color: #FFFFFF !important;
    }
    
    /* Dataframe */
    .stDataFrame {
        background-color: #1e1e1e !important;
    }
    .stDataFrame * {
        color: #FFFFFF !important;
    }
    
    /* Info boxes */
    .stAlert {
        background-color: #2d2d2d !important;
        color: #FFFFFF !important;
    }
    .stAlert * {
        color: #FFFFFF !important;
    }
    </style>
""", unsafe_allow_html=True)

# Data file
DATA_FILE = "fitness_data.json"

# Load data
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []

# Save data
def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

# Initialize session state
if 'fitness_data' not in st.session_state:
    st.session_state.fitness_data = load_data()
    
    # Add sample data if empty
    if len(st.session_state.fitness_data) == 0:
        today = datetime.now()
        for i in range(7):
            date = (today - timedelta(days=6-i)).strftime("%Y-%m-%d")
            st.session_state.fitness_data.append({
                "date": date,
                "steps": random.randint(5000, 12000),
                "workout_type": random.choice(["Cardio", "Strength", "Yoga", "Running", "Walking"]),
                "duration": random.randint(20, 60),
                "calories": random.randint(200, 600),
                "mood": random.choice(["😊 Happy", "😐 Neutral", "😌 Calm", "😤 Intense"])
            })
        save_data(st.session_state.fitness_data)

# Sidebar - Add Workout
with st.sidebar:
    st.markdown("## 🏋️ Log Workout")
    
    with st.form("add_workout_form"):
        date = st.date_input("Date", datetime.now())
        steps = st.number_input("Steps", min_value=0, step=100, value=5000)
        workout_type = st.selectbox("Workout Type", ["Cardio", "Strength", "Yoga", "Running", "Walking", "Cycling", "Swimming", "Other"])
        duration = st.number_input("Duration (minutes)", min_value=1, max_value=180, value=30)
        calories = st.number_input("Calories Burned", min_value=0, max_value=2000, value=300)
        mood = st.selectbox("Mood", ["😊 Happy", "😐 Neutral", "😌 Calm", "😤 Intense", "😴 Tired", "🔥 Energized"])
        
        submitted = st.form_submit_button("➕ Log Workout", use_container_width=True)
        if submitted:
            st.session_state.fitness_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "steps": steps,
                "workout_type": workout_type,
                "duration": duration,
                "calories": calories,
                "mood": mood
            })
            save_data(st.session_state.fitness_data)
            st.success("✅ Workout logged!")
            st.rerun()
    
    st.divider()
    
    # Quick Stats
    st.markdown("## 📊 Quick Stats")
    
    if st.session_state.fitness_data:
        total_workouts = len(st.session_state.fitness_data)
        total_calories = sum(d['calories'] for d in st.session_state.fitness_data)
        avg_duration = sum(d['duration'] for d in st.session_state.fitness_data) // total_workouts
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🏋️ Workouts", total_workouts)
        with col2:
            st.metric("🔥 Calories", f"{total_calories:,}")
        with col3:
            st.metric("⏱️ Avg Min", avg_duration)

# Main content
st.markdown("# 🏋️ Fitness Tracker")

# Check if data exists
if len(st.session_state.fitness_data) == 0:
    st.info("👋 No fitness data yet! Log your first workout using the sidebar.")
    st.stop()

# Convert to DataFrame
df = pd.DataFrame(st.session_state.fitness_data)
df['date'] = pd.to_datetime(df['date'])

# Get today's date
today = datetime.now().strftime("%Y-%m-%d")
today_data = df[df['date'].dt.strftime('%Y-%m-%d') == today]

# Today's Summary
st.markdown("## 📅 Today's Summary")
if not today_data.empty:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>👣 Steps</h3>
            <h2>{today_data.iloc[0]['steps']:,}</h2>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🔥 Calories</h3>
            <h2>{today_data.iloc[0]['calories']}</h2>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>⏱️ Duration</h3>
            <h2>{today_data.iloc[0]['duration']} min</h2>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>😊 Mood</h3>
            <h2>{today_data.iloc[0]['mood']}</h2>
        </div>
        """, unsafe_allow_html=True)
else:
    st.info("No workout logged today. Log one now! 💪")

st.divider()

# Charts
st.markdown("## 📊 Progress Charts")

# Date range filter
col1, col2 = st.columns([2, 1])
with col1:
    days_filter = st.selectbox("Select period:", ["Last 7 Days", "Last 30 Days", "All Time"])
with col2:
    chart_type = st.selectbox("Chart type:", ["Steps", "Calories", "Duration"])

# Filter data
if days_filter == "Last 7 Days":
    df_filtered = df[df['date'] >= (datetime.now() - timedelta(days=7))]
elif days_filter == "Last 30 Days":
    df_filtered = df[df['date'] >= (datetime.now() - timedelta(days=30))]
else:
    df_filtered = df.copy()

# Create charts
if not df_filtered.empty:
    # Chart 1: Trends
    fig1 = px.line(
        df_filtered.sort_values('date'),
        x='date',
        y=chart_type.lower(),
        title=f'{chart_type} Over Time',
        markers=True,
        color_discrete_sequence=['#4CAF50']
    )
    fig1.update_layout(
        plot_bgcolor='#1e1e1e',
        paper_bgcolor='#1e1e1e',
        font_color='white',
        xaxis_title="Date",
        yaxis_title=chart_type,
        title_font_color='white'
    )
    fig1.update_xaxes(gridcolor='#333333')
    fig1.update_yaxes(gridcolor='#333333')
    st.plotly_chart(fig1, use_container_width=True)

    # Chart 2: Workout Distribution
    col1, col2 = st.columns(2)
    with col1:
        workout_counts = df_filtered['workout_type'].value_counts()
        fig2 = px.pie(
            values=workout_counts.values,
            names=workout_counts.index,
            title='Workout Type Distribution',
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig2.update_layout(
            plot_bgcolor='#1e1e1e',
            paper_bgcolor='#1e1e1e',
            font_color='white',
            title_font_color='white'
        )
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        # Mood distribution
        mood_counts = df_filtered['mood'].value_counts()
        fig3 = px.bar(
            x=mood_counts.index,
            y=mood_counts.values,
            title='Mood Distribution',
            color=mood_counts.index,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig3.update_layout(
            plot_bgcolor='#1e1e1e',
            paper_bgcolor='#1e1e1e',
            font_color='white',
            xaxis_title="Mood",
            yaxis_title="Count",
            title_font_color='white'
        )
        fig3.update_xaxes(gridcolor='#333333')
        fig3.update_yaxes(gridcolor='#333333')
        st.plotly_chart(fig3, use_container_width=True)

# Data Table
st.divider()
st.markdown("## 📋 Workout History")

# Show data table
st.dataframe(
    df.sort_values('date', ascending=False),
    use_container_width=True,
    hide_index=True
)

# Delete all button
if st.button("🗑️ Delete All Data", type="primary"):
    st.session_state.fitness_data = []
    save_data(st.session_state.fitness_data)
    st.rerun()

# Footer
st.divider()
st.caption(f"📅 Total workouts: {len(st.session_state.fitness_data)} | Built with ❤️ using Streamlit")