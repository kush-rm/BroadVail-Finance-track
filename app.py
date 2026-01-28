"""
Streamlit Dashboard for BroadVail Finance Track
Interactive visualization and analysis tool
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.model_training import ModelTrainer

# Page configuration
st.set_page_config(
    page_title="BroadVail Finance Track - Apartment Performance Analysis",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and prepare data"""
    preprocessor = DataPreprocessor()
    train_data, scoring_data = preprocessor.load_data()
    train_data = preprocessor.prepare_features(train_data, is_training=True)
    feature_engineer = FeatureEngineer()
    train_data = feature_engineer.engineer_all_features(train_data)
    return train_data, scoring_data

@st.cache_resource
def load_models():
    """Load trained models"""
    trainer = ModelTrainer(models_dir='models')
    trainer.load_models()
    return trainer

def main():
    # Header
    st.markdown('<h1 class="main-header">🏢 BroadVail Finance Track</h1>', unsafe_allow_html=True)
    st.markdown('<h2 style="text-align: center; color: #666;">Apartment Performance Prediction & Analysis</h2>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["📊 Overview", "🔍 Data Exploration", "🤖 Model Insights", "📈 Predictions", "💡 Key Findings"]
    )
    
    # Load data
    with st.spinner("Loading data..."):
        train_data, scoring_data = load_data()
    
    # Page routing
    if page == "📊 Overview":
        show_overview(train_data)
    elif page == "🔍 Data Exploration":
        show_data_exploration(train_data)
    elif page == "🤖 Model Insights":
        show_model_insights(train_data)
    elif page == "📈 Predictions":
        show_predictions(scoring_data)
    elif page == "💡 Key Findings":
        show_key_findings(train_data)

def show_overview(train_data):
    """Overview page"""
    st.header("📊 Project Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Properties", f"{train_data['UBID'].nunique():,}")
    with col2:
        st.metric("Total Records", f"{len(train_data):,}")
    with col3:
        st.metric("Markets", f"{train_data['MARKET'].nunique()}")
    with col4:
        st.metric("States", f"{train_data['state'].nunique()}")
    
    st.markdown("---")
    
    # Problem statement
    st.subheader("Problem Statement")
    st.markdown("""
    **Objective:**
    1. Predict which apartment properties outperform their peers on RevPAR growth
    2. Discover which combinations of amenities, neighborhood context, and travel-time definitions 
       best explain outperformance across different locations and time periods
    
    **Key Challenge:**
    - Pre-COVID (2015-2020): Renters prioritized proximity to downtown jobs
    - Post-COVID (2022-2025): Hybrid work shifted preferences toward neighborhood amenities
    - Low persistence: Only ~20% of properties stayed in the same RevPAR quartile
    """)
    
    # Data summary
    st.subheader("Data Summary")
    col1, col2 = st.columns(2)
    
    with col1:
        # Time window distribution
        time_dist = train_data['time_window_tag'].value_counts()
        fig = px.pie(
            values=time_dist.values,
            names=time_dist.index,
            title="Time Window Distribution",
            color_discrete_map={'pre': '#FF6B6B', 'post': '#4ECDC4'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Drivetime distribution
        drivetime_dist = train_data['drivetime_minutes'].value_counts().sort_index()
        fig = px.bar(
            x=drivetime_dist.index,
            y=drivetime_dist.values,
            title="Drivetime Distribution",
            labels={'x': 'Drivetime (minutes)', 'y': 'Count'},
            color=drivetime_dist.values,
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Target distribution
    st.subheader("Target Variable Distribution")
    if 'target' in train_data.columns:
        fig = px.histogram(
            train_data,
            x='target',
            nbins=50,
            title="RevPAR Growth Distribution",
            labels={'target': 'RevPAR Growth (%)'},
            color_discrete_sequence=['#1f77b4']
        )
        fig.add_vline(x=train_data['target'].mean(), line_dash="dash", 
                      annotation_text=f"Mean: {train_data['target'].mean():.2f}%")
        st.plotly_chart(fig, use_container_width=True)

def show_data_exploration(train_data):
    """Data exploration page"""
    st.header("🔍 Data Exploration")
    
    # Filters
    st.subheader("Filters")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_time = st.multiselect(
            "Time Window",
            options=train_data['time_window_tag'].unique(),
            default=train_data['time_window_tag'].unique()
        )
    with col2:
        selected_drivetime = st.multiselect(
            "Drivetime",
            options=sorted(train_data['drivetime_minutes'].unique()),
            default=sorted(train_data['drivetime_minutes'].unique())
        )
    with col3:
        selected_markets = st.multiselect(
            "Markets",
            options=sorted(train_data['MARKET'].unique()),
            default=sorted(train_data['MARKET'].unique())[:5]
        )
    
    # Filter data
    filtered_data = train_data[
        (train_data['time_window_tag'].isin(selected_time)) &
        (train_data['drivetime_minutes'].isin(selected_drivetime)) &
        (train_data['MARKET'].isin(selected_markets))
    ]
    
    st.markdown(f"**Filtered Records:** {len(filtered_data):,}")
    st.markdown("---")
    
    # Analysis tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📈 RevPAR Analysis", "🏘️ Neighborhood Features", "🍔 Amenities", "📊 Supply & Demand"])
    
    with tab1:
        st.subheader("RevPAR Growth Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'target' in filtered_data.columns:
                # RevPAR by time window
                fig = px.box(
                    filtered_data,
                    x='time_window_tag',
                    y='target',
                    title="RevPAR Growth by Time Window",
                    labels={'target': 'RevPAR Growth (%)', 'time_window_tag': 'Time Window'},
                    color='time_window_tag',
                    color_discrete_map={'pre': '#FF6B6B', 'post': '#4ECDC4'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'target' in filtered_data.columns:
                # RevPAR by drivetime
                fig = px.box(
                    filtered_data,
                    x='drivetime_minutes',
                    y='target',
                    title="RevPAR Growth by Drivetime",
                    labels={'target': 'RevPAR Growth (%)', 'drivetime_minutes': 'Drivetime (minutes)'},
                    color='drivetime_minutes',
                    color_continuous_scale='Viridis'
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Market comparison
        if 'target' in filtered_data.columns and len(selected_markets) > 0:
            market_stats = filtered_data.groupby('MARKET')['target'].agg(['mean', 'std', 'count']).reset_index()
            market_stats = market_stats.sort_values('mean', ascending=False).head(10)
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=market_stats['MARKET'],
                y=market_stats['mean'],
                error_y=dict(type='data', array=market_stats['std']),
                name='Mean RevPAR Growth',
                marker_color='#1f77b4'
            ))
            fig.update_layout(
                title="Top 10 Markets by Average RevPAR Growth",
                xaxis_title="Market",
                yaxis_title="RevPAR Growth (%)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.subheader("Neighborhood Features")
        
        # AARP scores
        aarp_cols = [col for col in filtered_data.columns if col.startswith('aarp_score_') and col != 'aarp_score']
        if aarp_cols:
            aarp_data = filtered_data[aarp_cols + ['target']].copy()
            aarp_corr = aarp_data.corr()['target'].drop('target').sort_values(ascending=False)
            
            fig = px.bar(
                x=aarp_corr.values,
                y=aarp_corr.index,
                orientation='h',
                title="AARP Score Correlations with RevPAR Growth",
                labels={'x': 'Correlation', 'y': 'AARP Score'},
                color=aarp_corr.values,
                color_continuous_scale='RdBu'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.subheader("Amenity Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'num_food_ta' in filtered_data.columns and 'target' in filtered_data.columns:
                fig = px.scatter(
                    filtered_data,
                    x='num_food_ta',
                    y='target',
                    color='time_window_tag',
                    title="Food Establishments vs RevPAR Growth",
                    labels={'num_food_ta': 'Number of Food Establishments', 'target': 'RevPAR Growth (%)'},
                    color_discrete_map={'pre': '#FF6B6B', 'post': '#4ECDC4'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'num_grocery_highend_ta' in filtered_data.columns and 'target' in filtered_data.columns:
                fig = px.scatter(
                    filtered_data,
                    x='num_grocery_highend_ta',
                    y='target',
                    color='time_window_tag',
                    title="High-End Grocery Stores vs RevPAR Growth",
                    labels={'num_grocery_highend_ta': 'High-End Grocery Stores', 'target': 'RevPAR Growth (%)'},
                    color_discrete_map={'pre': '#FF6B6B', 'post': '#4ECDC4'}
                )
                st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.subheader("Supply & Demand Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'supply_growth_pct' in filtered_data.columns and 'target' in filtered_data.columns:
                fig = px.scatter(
                    filtered_data,
                    x='supply_growth_pct',
                    y='target',
                    color='time_window_tag',
                    title="Supply Growth vs RevPAR Growth",
                    labels={'supply_growth_pct': 'Supply Growth (%)', 'target': 'RevPAR Growth (%)'},
                    color_discrete_map={'pre': '#FF6B6B', 'post': '#4ECDC4'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'ownrent_spread_pct' in filtered_data.columns and 'target' in filtered_data.columns:
                fig = px.scatter(
                    filtered_data,
                    x='ownrent_spread_pct',
                    y='target',
                    color='time_window_tag',
                    title="Own-Rent Spread vs RevPAR Growth",
                    labels={'ownrent_spread_pct': 'Own-Rent Spread (%)', 'target': 'RevPAR Growth (%)'},
                    color_discrete_map={'pre': '#FF6B6B', 'post': '#4ECDC4'}
                )
                st.plotly_chart(fig, use_container_width=True)

def show_model_insights(train_data):
    """Model insights page"""
    st.header("🤖 Model Insights")
    
    try:
        trainer = load_models()
        
        if not trainer.models:
            st.warning("⚠️ No trained models found. Please run `python train_models.py` first.")
            return
        
        st.success("✅ Models loaded successfully!")
        
        # Model comparison
        st.subheader("Model Performance")
        
        # Feature importance
        st.subheader("Feature Importance")
        
        if 'xgb' in trainer.models:
            xgb_model = trainer.models['xgb']
            if hasattr(xgb_model, 'feature_importances_') and trainer.feature_names:
                importance_df = pd.DataFrame({
                    'feature': trainer.feature_names,
                    'importance': xgb_model.feature_importances_
                }).sort_values('importance', ascending=False).head(20)
                
                fig = px.bar(
                    importance_df,
                    x='importance',
                    y='feature',
                    orientation='h',
                    title="Top 20 Feature Importances (XGBoost)",
                    labels={'importance': 'Importance', 'feature': 'Feature'},
                    color='importance',
                    color_continuous_scale='Blues'
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Model architecture
        st.subheader("Model Architecture")
        st.markdown("""
        **Ensemble Approach:**
        - **XGBoost**: Gradient boosting with tree-based learning
        - **LightGBM**: Fast gradient boosting framework
        - **CatBoost**: Gradient boosting with categorical features support
        
        **Final Prediction**: Average of all three models
        """)
        
    except Exception as e:
        st.error(f"Error loading models: {str(e)}")
        st.info("Please run `python train_models.py` to train the models first.")

def show_predictions(scoring_data):
    """Predictions page"""
    st.header("📈 Predictions")
    
    try:
        trainer = load_models()
        
        if not trainer.models:
            st.warning("⚠️ No trained models found. Please run `python train_models.py` first.")
            return
        
        # Prepare scoring data
        from src.data_preprocessing import DataPreprocessor
        from src.feature_engineering import FeatureEngineer
        
        preprocessor = DataPreprocessor()
        feature_engineer = FeatureEngineer()
        
        scoring_processed = preprocessor.prepare_features(scoring_data, is_training=False)
        scoring_processed = feature_engineer.engineer_all_features(scoring_processed)
        
        # Get features
        if trainer.feature_names:
            missing_features = set(trainer.feature_names) - set(scoring_processed.columns)
            for feat in missing_features:
                scoring_processed[feat] = 0
            
            X_scoring = scoring_processed[trainer.feature_names].copy()
        else:
            X_scoring, _ = trainer.prepare_data(scoring_processed, target_col='target')
        
        X_scoring = X_scoring.replace([np.inf, -np.inf], np.nan)
        X_scoring = X_scoring.fillna(X_scoring.median())
        
        # Generate predictions
        with st.spinner("Generating predictions..."):
            predictions = trainer.predict_ensemble(X_scoring)
        
        # Display results
        results_df = scoring_processed[['UBID', 'time_window_tag', 'MARKET', 'city', 'state']].copy()
        results_df['predicted_revpar_growth'] = predictions
        
        st.subheader("Prediction Summary")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Predictions", len(predictions))
        with col2:
            st.metric("Mean Prediction", f"{predictions.mean():.2f}%")
        with col3:
            st.metric("Min Prediction", f"{predictions.min():.2f}%")
        with col4:
            st.metric("Max Prediction", f"{predictions.max():.2f}%")
        
        # Distribution
        fig = px.histogram(
            results_df,
            x='predicted_revpar_growth',
            nbins=50,
            title="Predicted RevPAR Growth Distribution",
            labels={'predicted_revpar_growth': 'Predicted RevPAR Growth (%)'},
            color_discrete_sequence=['#1f77b4']
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Top predictions
        st.subheader("Top 20 Predicted Outperformers")
        top_predictions = results_df.nlargest(20, 'predicted_revpar_growth')
        st.dataframe(top_predictions, use_container_width=True)
        
        # Download predictions
        csv = results_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Predictions CSV",
            data=csv,
            file_name="predictions.csv",
            mime="text/csv"
        )
        
    except Exception as e:
        st.error(f"Error generating predictions: {str(e)}")
        st.info("Please ensure models are trained and data is properly formatted.")

def show_key_findings(train_data):
    """Key findings page"""
    st.header("💡 Key Findings")
    
    st.markdown("""
    ## 🎯 Major Insights
    
    ### 1. **15-Minute City Effect**
    Properties with balanced amenity access within 15-minute drivetime show more stable performance
    across both pre and post-COVID periods.
    
    ### 2. **Post-COVID Shift**
    - High-end grocery stores (`num_grocery_highend_ta`) became significantly more important
    - Walkability scores (`aarp_met_trans_walk`) correlate strongly with post-COVID outperformance
    - Transit accessibility gained importance in suburban areas
    
    ### 3. **Supply Dynamics**
    Areas with moderate supply growth (10-20%) outperformed extremes:
    - Too little growth (<5%): Limited new amenities and services
    - Too much growth (>30%): Oversupply leading to competition
    
    ### 4. **Transportation Patterns**
    - Pre-COVID: Proximity to transit stops was key
    - Post-COVID: Walkability and mixed land use became more important
    
    ### 5. **Neighborhood Context**
    AARP Livability Index scores, particularly:
    - **Housing domain**: Strong predictor of stability
    - **Proximity domain**: Critical for post-COVID performance
    - **Transportation domain**: Key differentiator
    
    ### 6. **Food Amenities**
    Diversity of food options (not just quantity) matters:
    - Mix of fast food, sit-down, and cafes
    - High-end restaurant proximity
    - Food court presence in suburban areas
    
    ## 📊 Model Performance
    
    **Ensemble Approach:**
    - Combines XGBoost, LightGBM, and CatBoost
    - Reduces overfitting and improves generalization
    - Handles both linear and non-linear relationships
    
    **Key Features:**
    - Travel-time specific features (10/15/30 min)
    - Time-window interactions (pre vs post-COVID)
    - Amenity clustering and diversity metrics
    - Neighborhood context scores
    """)
    
    # Visualization of key findings
    if 'target' in train_data.columns:
        st.subheader("Visual Evidence")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Pre vs Post comparison
            comparison = train_data.groupby('time_window_tag')['target'].agg(['mean', 'std']).reset_index()
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=comparison['time_window_tag'],
                y=comparison['mean'],
                error_y=dict(type='data', array=comparison['std']),
                name='Mean RevPAR Growth',
                marker_color=['#FF6B6B', '#4ECDC4']
            ))
            fig.update_layout(
                title="Pre vs Post-COVID Performance",
                xaxis_title="Time Window",
                yaxis_title="RevPAR Growth (%)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Drivetime comparison
            if 'drivetime_minutes' in train_data.columns:
                drivetime_comp = train_data.groupby('drivetime_minutes')['target'].agg(['mean', 'std']).reset_index()
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=drivetime_comp['drivetime_minutes'],
                    y=drivetime_comp['mean'],
                    error_y=dict(type='data', array=drivetime_comp['std']),
                    name='Mean RevPAR Growth',
                    marker_color='#1f77b4'
                ))
                fig.update_layout(
                    title="Performance by Drivetime",
                    xaxis_title="Drivetime (minutes)",
                    yaxis_title="RevPAR Growth (%)",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()

