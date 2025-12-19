"""
TRACE - Streamlit Dashboard
Interactive frontend for behavioral anomaly detection visualization
"""

import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time


# Configuration
BACKEND_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="TRACE - Anomaly Detection",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .anomaly-alert {
        background-color: #ffebee;
        border-left: 5px solid #f44336;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.3rem;
    }
    .normal-status {
        background-color: #e8f5e9;
        border-left: 5px solid #4caf50;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.3rem;
    }
    </style>
""", unsafe_allow_html=True)


def check_backend_health():
    """Check if backend server is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def generate_activity_data(normal_count=20, anomaly_count=3):
    """Call backend API to generate simulated activity data"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/generate_data",
            json={"normal_count": normal_count, "anomaly_count": anomaly_count},
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to generate data: {str(e)}")
        return None


def detect_anomalies(activities):
    """Call backend API to detect anomalies"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/detect",
            json=activities,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to detect anomalies: {str(e)}")
        return None


def display_header():
    """Display application header"""
    st.markdown('<div class="main-header">🔍 TRACE</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">AI-Powered Behavioral Anomaly Detection System</div>',
        unsafe_allow_html=True
    )
    st.markdown("---")


def display_summary_metrics(summary):
    """Display summary metrics in columns"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📊 Total Activities",
            value=summary['total_activities']
        )
    
    with col2:
        st.metric(
            label="✅ Normal",
            value=summary['normal_count'],
            delta=f"{100 - summary['anomaly_rate']:.1f}%"
        )
    
    with col3:
        st.metric(
            label="⚠️ Anomalous",
            value=summary['anomalous_count'],
            delta=f"{summary['anomaly_rate']:.1f}%",
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            label="🎯 Max Risk Score",
            value=f"{summary['max_risk_score']:.1f}",
            delta=f"Avg: {summary['avg_risk_score']:.1f}"
        )


def create_risk_score_chart(df):
    """Create bar chart of risk scores"""
    # Sort by risk score
    df_sorted = df.sort_values('risk_score', ascending=False)
    
    # Color by label
    colors = df_sorted['label'].apply(
        lambda x: '#f44336' if x == 'ANOMALOUS' else '#4caf50'
    )
    
    fig = go.Figure(data=[
        go.Bar(
            x=df_sorted.index,
            y=df_sorted['risk_score'],
            marker_color=colors,
            text=df_sorted['risk_score'].round(1),
            textposition='auto',
            hovertemplate='<b>Index:</b> %{x}<br>' +
                         '<b>Risk Score:</b> %{y:.2f}<br>' +
                         '<b>User:</b> %{customdata[0]}<br>' +
                         '<b>Label:</b> %{customdata[1]}<extra></extra>',
            customdata=df_sorted[['user_id', 'label']]
        )
    ])
    
    fig.update_layout(
        title="Risk Score Distribution",
        xaxis_title="Activity Index",
        yaxis_title="Risk Score",
        height=400,
        showlegend=False,
        hovermode='x unified'
    )
    
    return fig


def create_transaction_analysis(df):
    """Create scatter plot for transaction analysis"""
    fig = px.scatter(
        df,
        x='transaction_amount',
        y='action_frequency',
        size='session_duration',
        color='label',
        color_discrete_map={'NORMAL': '#4caf50', 'ANOMALOUS': '#f44336'},
        hover_data=['user_id', 'location', 'risk_score'],
        title="Transaction Amount vs Action Frequency",
        labels={
            'transaction_amount': 'Transaction Amount ($)',
            'action_frequency': 'Action Frequency',
            'label': 'Classification'
        }
    )
    
    fig.update_layout(height=400)
    return fig


def display_activity_table(df):
    """Display activity data in a styled table"""
    # Select columns to display
    display_columns = [
        'user_id', 'login_time', 'location', 'transaction_amount',
        'session_duration', 'action_frequency', 'risk_score', 'label'
    ]
    
    df_display = df[display_columns].copy()
    
    # Round numeric columns
    df_display['transaction_amount'] = df_display['transaction_amount'].round(2)
    df_display['session_duration'] = df_display['session_duration'].round(1)
    df_display['risk_score'] = df_display['risk_score'].round(2)
    
    # Rename columns for better display
    df_display.columns = [
        'User ID', 'Login Time', 'Location', 'Transaction ($)',
        'Session (min)', 'Actions', 'Risk Score', 'Status'
    ]
    
    # Style the dataframe
    def highlight_anomalies(row):
        if row['Status'] == 'ANOMALOUS':
            return ['background-color: #ffebee'] * len(row)
        else:
            return ['background-color: #e8f5e9'] * len(row)
    
    styled_df = df_display.style.apply(highlight_anomalies, axis=1)
    
    st.dataframe(styled_df, use_container_width=True, height=400)


def display_anomaly_alerts(df):
    """Display alerts for detected anomalies"""
    anomalies = df[df['label'] == 'ANOMALOUS'].sort_values('risk_score', ascending=False)
    
    if len(anomalies) == 0:
        st.markdown(
            '<div class="normal-status">✅ <b>All Clear!</b> No anomalous activities detected.</div>',
            unsafe_allow_html=True
        )
        return
    
    st.markdown(f"### 🚨 {len(anomalies)} Suspicious Activities Detected")
    
    for idx, row in anomalies.iterrows():
        with st.expander(f"⚠️ Alert #{idx} - Risk Score: {row['risk_score']:.1f}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**User ID:** {row['user_id']}")
                st.write(f"**Login Time:** {row['login_time']}")
                st.write(f"**Location:** {row['location']}")
            
            with col2:
                st.write(f"**Transaction Amount:** ${row['transaction_amount']:.2f}")
                st.write(f"**Session Duration:** {row['session_duration']:.1f} min")
                st.write(f"**Action Frequency:** {int(row['action_frequency'])}")
            
            # Risk assessment
            if row['risk_score'] > 80:
                risk_level = "🔴 **CRITICAL**"
            elif row['risk_score'] > 60:
                risk_level = "🟡 **HIGH**"
            else:
                risk_level = "🟠 **MODERATE**"
            
            st.markdown(f"**Risk Level:** {risk_level}")


def main():
    """Main application function"""
    
    # Display header
    display_header()
    
    # Check backend health
    with st.spinner("Checking backend connection..."):
        backend_healthy = check_backend_health()
    
    if not backend_healthy:
        st.error("⚠️ Backend server is not running!")
        st.info("Please start the backend server first:")
        st.code("cd backend\npython main.py", language="bash")
        st.stop()
    
    st.success("✅ Connected to backend server")
    
    # Sidebar controls
    st.sidebar.title("⚙️ Control Panel")
    st.sidebar.markdown("---")
    
    st.sidebar.subheader("Data Generation")
    normal_count = st.sidebar.slider(
        "Normal Activities",
        min_value=10,
        max_value=50,
        value=20,
        step=5
    )
    
    anomaly_count = st.sidebar.slider(
        "Anomalous Activities",
        min_value=0,
        max_value=10,
        value=3,
        step=1
    )
    
    generate_button = st.sidebar.button(
        "🔄 Generate & Analyze",
        type="primary",
        use_container_width=True
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📖 About")
    st.sidebar.info(
        "**TRACE** uses AI-powered Isolation Forest algorithm to detect "
        "suspicious patterns in user behavior. Activities are scored based on "
        "deviation from normal behavioral baselines."
    )
    
    # Initialize session state
    if 'detection_results' not in st.session_state:
        st.session_state.detection_results = None
    
    # Generate and analyze data
    if generate_button:
        with st.spinner("Generating activity data..."):
            data_response = generate_activity_data(normal_count, anomaly_count)
        
        if data_response:
            st.success(f"✓ Generated {data_response['count']} activities")
            
            with st.spinner("Analyzing for anomalies..."):
                time.sleep(0.5)  # Brief delay for effect
                detection_response = detect_anomalies(data_response['data'])
            
            if detection_response:
                st.session_state.detection_results = detection_response
                st.success("✓ Anomaly detection complete!")
                st.balloons()
    
    # Display results if available
    if st.session_state.detection_results:
        results = st.session_state.detection_results
        df = pd.DataFrame(results['results'])
        summary = results['summary']
        
        # Summary metrics
        st.markdown("## 📊 Detection Summary")
        display_summary_metrics(summary)
        
        st.markdown("---")
        
        # Anomaly alerts
        st.markdown("## 🚨 Security Alerts")
        display_anomaly_alerts(df)
        
        st.markdown("---")
        
        # Visualizations
        st.markdown("## 📈 Visual Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(
                create_risk_score_chart(df),
                use_container_width=True
            )
        
        with col2:
            st.plotly_chart(
                create_transaction_analysis(df),
                use_container_width=True
            )
        
        st.markdown("---")
        
        # Detailed activity table
        st.markdown("## 📋 Detailed Activity Log")
        display_activity_table(df)
        
        # Download option
        st.markdown("---")
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Results as CSV",
            data=csv,
            file_name=f"trace_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    else:
        # Welcome screen
        st.markdown("## 👋 Welcome to TRACE")
        st.info(
            "Click the **Generate & Analyze** button in the sidebar to start detecting anomalies!"
        )
        
        # Feature highlights
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### 🤖 AI-Powered")
            st.write("Uses Isolation Forest machine learning algorithm")
        
        with col2:
            st.markdown("### 📊 Real-time")
            st.write("Instant anomaly detection and scoring")
        
        with col3:
            st.markdown("### 🎯 Accurate")
            st.write("Trained on behavioral patterns")


if __name__ == "__main__":
    main()
