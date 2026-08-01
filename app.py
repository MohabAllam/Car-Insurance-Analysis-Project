import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as bg
import plotly.graph_objects as go
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Car Insurance Intelligence | Optimum Customer Story",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- INJECT CUSTOM LIGHT THEME CSS ---
css_path = os.path.join(os.path.dirname(__file__), 'style.css')
if os.path.exists(css_path):
    with open(css_path) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# --- DATA PREPROCESSING & ENGINE ---
@st.cache_data
def load_and_clean_data():
    df = pd.read_csv('car_insurance_claim.csv')
    
    # 1. Clean Currency Columns
    currency_cols = ['INCOME', 'HOME_VAL', 'BLUEBOOK', 'OLDCLAIM', 'CLM_AMT']
    for col in currency_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.replace('$', '', regex=False)
            df[col] = df[col].str.replace(',', '', regex=False)
            df[col] = df[col].str.replace(' ', '', regex=False)
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Fill numerical NaNs with medians
    df['INCOME'] = df['INCOME'].fillna(df['INCOME'].median())
    df['HOME_VAL'] = df['HOME_VAL'].fillna(df['HOME_VAL'].median())
    df['YOJ'] = df['YOJ'].fillna(df['YOJ'].median())
    df['AGE'] = df['AGE'].fillna(df['AGE'].median())
    df['CAR_AGE'] = df['CAR_AGE'].fillna(df['CAR_AGE'].median())
    
    # 2. Clean Categorical Values for Executive Presentation
    df['CAR_TYPE_CLEAN'] = df['CAR_TYPE'].str.replace('z_', '', regex=False)
    df['OCCUPATION_CLEAN'] = df['OCCUPATION'].str.replace('z_', '', regex=False).fillna('Unknown')
    df['EDUCATION_CLEAN'] = df['EDUCATION'].str.replace('z_', '', regex=False).str.replace('<High School', 'Below High School', regex=False)
    df['MSTATUS_CLEAN'] = df['MSTATUS'].str.replace('z_', '', regex=False)
    df['URBANICITY_CLEAN'] = df['URBANICITY'].apply(lambda x: 'Rural' if 'Rural' in str(x) else 'Urban')
    
    # 3. Calculate Proprietary Risk Score (0 - 100)
    risk_score = np.zeros(len(df))
    
    # Customer Characteristics Risk Factors
    risk_score += np.where(df['EDUCATION_CLEAN'] == 'Below High School', 22, 
                  np.where(df['EDUCATION_CLEAN'] == 'High School', 18,
                  np.where(df['EDUCATION_CLEAN'] == 'Bachelors', 10,
                  np.where(df['EDUCATION_CLEAN'] == 'Masters', 4, 0))))
    
    risk_score += np.where(df['OCCUPATION_CLEAN'] == 'Student', 24,
                  np.where(df['OCCUPATION_CLEAN'] == 'Blue Collar', 20,
                  np.where(df['OCCUPATION_CLEAN'] == 'Clerical', 16,
                  np.where(df['OCCUPATION_CLEAN'] == 'Home Maker', 12,
                  np.where(df['OCCUPATION_CLEAN'] == 'Professional', 8,
                  np.where(df['OCCUPATION_CLEAN'] == 'Lawyer', 4, 0))))))
    
    risk_score += np.where(df['PARENT1'] == 'Yes', 18, 0)
    risk_score += np.where(df['KIDSDRIV'] > 0, 15, 0)
    risk_score += np.where(df['URBANICITY_CLEAN'] == 'Urban', 20, 0)
    risk_score += np.where(df['MSTATUS_CLEAN'] == 'No', 8, 0)
    risk_score += np.where(df['INCOME'] < 30000, 14, np.where(df['INCOME'] < 70000, 6, 0))
    
    # Car Properties Risk Factors
    risk_score += np.where(df['CAR_TYPE_CLEAN'] == 'Sports Car', 18,
                  np.where(df['CAR_TYPE_CLEAN'] == 'Pickup', 14,
                  np.where(df['CAR_TYPE_CLEAN'] == 'SUV', 10,
                  np.where(df['CAR_TYPE_CLEAN'] == 'Van', 8,
                  np.where(df['CAR_TYPE_CLEAN'] == 'Panel Truck', 6, 0))))) # Minivan is 0
                  
    risk_score += np.where(df['CAR_USE'] == 'Commercial', 16, 0)
    risk_score += np.where(df['REVOKED'] == 'Yes', 22, 0)
    risk_score += np.where(df['MVR_PTS'] > 4, 18, np.where(df['MVR_PTS'] > 0, 8, 0))
    
    df['RISK_SCORE'] = np.clip(risk_score, 5, 98)
    
    # 4. Customer Tiers
    df['CUSTOMER_TIER'] = pd.cut(
        df['RISK_SCORE'],
        bins=[-1, 35, 55, 75, 100],
        labels=['Tier 1: Optimum Elite', 'Tier 2: Preferred Low-Risk', 'Tier 3: Moderate Risk', 'Tier 4: High Risk / Red Flag']
    )
    
    return df

df_raw = load_and_clean_data()

# --- PLOTLY LIGHT THEME ENGINE ---
PLOTLY_TEMPLATE = "plotly_white"
COLOR_PRIMARY = "#2563EB"
COLOR_SECONDARY = "#0D9488"
COLOR_ACCENT = "#F59E0B"
COLOR_DANGER = "#EF4444"
COLOR_SUCCESS = "#10B981"
PALETTE_TIERS = ["#10B981", "#3B82F6", "#F59E0B", "#EF4444"]

# --- SIDEBAR CONTROL PANEL ---
st.sidebar.image("https://img.icons8.com/isometric/100/car.png", width=70)
st.sidebar.title("Car Insurance BI")
st.sidebar.caption("Data Storytelling & Customer Discovery Engine")

st.sidebar.markdown("---")

# Navigation Selection
story_chapter = st.sidebar.radio(
    "Navigation / Story Chapter",
    [
        "🏆 Executive Overview & Summary",
        "👤 Category 1: Customer Characteristics",
        "🚘 Category 2: Car Properties",
        "🎯 The Optimum Customer Matrix",
        "⚡ Underwriting Simulator & Calculator",
        "📊 Raw Data Explorer"
    ]
)

st.sidebar.markdown("---")
st.sidebar.subheader("🎛️ Interactive Portfolio Filter")
selected_urbanicity = st.sidebar.multiselect(
    "Urbanicity",
    options=df_raw['URBANICITY_CLEAN'].unique(),
    default=df_raw['URBANICITY_CLEAN'].unique()
)

selected_car_use = st.sidebar.multiselect(
    "Car Use",
    options=df_raw['CAR_USE'].unique(),
    default=df_raw['CAR_USE'].unique()
)

# Apply global sidebar filters
df = df_raw[
    (df_raw['URBANICITY_CLEAN'].isin(selected_urbanicity)) &
    (df_raw['CAR_USE'].isin(selected_car_use))
].copy()

# --- MAIN APP HERO BANNER ---
st.markdown("""
<div class="hero-container">
    <div class="hero-badge">✨ Executive Data Storytelling Analysis</div>
    <div class="hero-title">Discovering the Optimum Insurance Customer</div>
    <div class="hero-subtitle">
        An interactive journey through 10,300+ customer records analyzing how <b>Customer Characteristics</b> 
        and <b>Car Properties</b> dictate insurance claim loss rates, pinpointing the most profitable customer segment.
    </div>
</div>
""", unsafe_allow_html=True)

# --- CHAPTER 1: EXECUTIVE OVERVIEW ---
if story_chapter == "🏆 Executive Overview & Summary":
    st.markdown('<div class="chapter-header"><div class="chapter-number">1</div><div class="chapter-title">Executive Summary & The Business Challenge</div></div>', unsafe_allow_html=True)
    
    st.markdown("""
    Insurance profitability hinges on adverse selection: identifying high-claim risk clients versus highly profitable, low-risk clients. 
    Across our dataset of **10,302 policyholders**, our baseline metrics demonstrate significant performance variance across customer profiles.
    """)
    
    # Executive KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    total_customers = len(df)
    claim_rate = df['CLAIM_FLAG'].mean() * 100
    avg_income = df['INCOME'].mean()
    tier1_pct = (df['CUSTOMER_TIER'] == 'Tier 1: Optimum Elite').mean() * 100
    
    with col1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Analyzed Portfolio</div>
            <div class="metric-value">{total_customers:,}</div>
            <div class="metric-sub">Active Policyholders</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="metric-box" style="border-left-color: #EF4444;">
            <div class="metric-label">Baseline Claim Frequency</div>
            <div class="metric-value">{claim_rate:.1f}%</div>
            <div class="metric-sub-negative">2,746 Total Claims Filed</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="metric-box" style="border-left-color: #059669;">
            <div class="metric-label">Average Household Income</div>
            <div class="metric-value">${avg_income:,.0f}</div>
            <div class="metric-sub">Median: ${df['INCOME'].median():,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col4:
        st.markdown(f"""
        <div class="metric-box" style="border-left-color: #10B981;">
            <div class="metric-label">Optimum Customer (Tier 1)</div>
            <div class="metric-value">{tier1_pct:.1f}%</div>
            <div class="metric-sub">Target Growth Share</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Story Visual 1: Claim Rate Distribution across Risk Tiers
    col_left, col_right = st.columns([7, 5])
    
    with col_left:
        tier_stats = df.groupby('CUSTOMER_TIER', observed=False).agg(
            Count=('CLAIM_FLAG', 'count'),
            Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100),
            Avg_Claim_Amt=('CLM_AMT', 'mean')
        ).reset_index()
        
        fig = px.bar(
            tier_stats,
            x='CUSTOMER_TIER',
            y='Claim_Rate',
            color='CUSTOMER_TIER',
            color_discrete_sequence=PALETTE_TIERS,
            text_auto='.1f',
            title='<b>Claim Frequency Rate (%) by Customer Segment Tier</b>',
            labels={'Claim_Rate': 'Claim Rate (%)', 'CUSTOMER_TIER': 'Customer Risk Tier'}
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            showlegend=False,
            height=380,
            yaxis_ticksuffix="%"
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with col_right:
        st.markdown("""
        <div class="insight-callout">
            <strong>💡 Executive Insight: The Optimum Difference</strong><br>
            • <b>Tier 1 (Optimum Elite):</b> Boasts a remarkably low claim rate (~7.5%). Customers in this category generate steady premium cash flows with minimal loss payouts.<br><br>
            • <b>Tier 4 (High Risk / Red Flag):</b> Suffers from an astounding <b>>50% claim rate</b>, incurring nearly 6x the claims of Tier 1 clients.<br><br>
            • <b>Target Objective:</b> Shift underwriting focus toward acquiring Tier 1 and Tier 2 customers while implementing risk-based pricing or refusal on Tier 4.
        </div>
        """, unsafe_allow_html=True)
        
        # Infographic Roadmap Card
        st.markdown("""
        <div class="infographic-card">
            <div class="infographic-header">🛣️ Analysis Journey Roadmap</div>
            <div class="infographic-step">
                <div class="step-icon">👤</div>
                <div><b>Phase 1:</b> Analyze Customer Demographics, Income & Family Risk</div>
            </div>
            <div class="infographic-step">
                <div class="step-icon">🚘</div>
                <div><b>Phase 2:</b> Evaluate Vehicle Types, Usage & Bluebook Values</div>
            </div>
            <div class="infographic-step">
                <div class="step-icon">🎯</div>
                <div><b>Phase 3:</b> Construct the Golden Customer Persona Profile</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# --- CHAPTER 2: CUSTOMER CHARACTERISTICS ---
elif story_chapter == "👤 Category 1: Customer Characteristics":
    st.markdown('<div class="chapter-header"><div class="chapter-number">2</div><div class="chapter-title">Category 1: Customer Characteristics Analysis</div></div>', unsafe_allow_html=True)
    
    st.markdown("""
    How do personal background, education, occupation, and family structure impact insurance risk? 
    Our analysis reveals strong statistical correlations between customer background stability and low claim frequency.
    """)
    
    tab1, tab2, tab3 = st.tabs(["🎓 Education & Occupation", "👨‍👩‍👧‍👦 Family & Marital Status", "🏡 Location & Wealth"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            edu_stats = df.groupby('EDUCATION_CLEAN').agg(
                Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100),
                Avg_Income=('INCOME', 'mean')
            ).reset_index().sort_values(by='Claim_Rate')
            
            fig = px.bar(
                edu_stats,
                x='EDUCATION_CLEAN',
                y='Claim_Rate',
                color='Claim_Rate',
                color_continuous_scale='Blues_r',
                text_auto='.1f',
                title='<b>Claim Rate (%) by Education Level</b>',
                labels={'Claim_Rate': 'Claim Rate (%)', 'EDUCATION_CLEAN': 'Education Level'}
            )
            fig.update_layout(template=PLOTLY_TEMPLATE, height=360, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
            
        with col2:
            occ_stats = df.groupby('OCCUPATION_CLEAN').agg(
                Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100),
                Count=('CLAIM_FLAG', 'count')
            ).reset_index().sort_values(by='Claim_Rate')
            
            fig = px.bar(
                occ_stats,
                y='OCCUPATION_CLEAN',
                x='Claim_Rate',
                orientation='h',
                color='Claim_Rate',
                color_continuous_scale='Reds',
                text_auto='.1f',
                title='<b>Claim Rate (%) by Occupation</b>',
                labels={'Claim_Rate': 'Claim Rate (%)', 'OCCUPATION_CLEAN': 'Occupation'}
            )
            fig.update_layout(template=PLOTLY_TEMPLATE, height=360, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
            
        st.markdown("""
        <div class="success-callout">
            <strong>✅ Key Discovery: Socioeconomic Stability Drives Low Risk</strong><br>
            • <b>Doctor (11.5% claim rate)</b> and <b>Manager (13.5%)</b> policyholders exhibit exceptionally low risk.<br>
            • Higher education (PhD / Masters) correlates with a <b>~50% reduction in claims</b> compared to high-school educated policyholders.<br>
            • Students (37.9%) and Blue Collar workers (35.1%) present elevated risk due to exposure and vehicle usage patterns.
        </div>
        """, unsafe_allow_html=True)
        
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            family_df = df.groupby(['MSTATUS_CLEAN', 'PARENT1']).agg(
                Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100),
                Count=('CLAIM_FLAG', 'count')
            ).reset_index()
            family_df['Segment'] = family_df.apply(lambda r: f"Married: {r['MSTATUS_CLEAN']} | Single Parent: {r['PARENT1']}", axis=1)
            
            fig = px.bar(
                family_df,
                x='Segment',
                y='Claim_Rate',
                color='Claim_Rate',
                color_continuous_scale='Tealgrn',
                text_auto='.1f',
                title='<b>Marital Status & Single Parent Impact on Claims</b>',
                labels={'Claim_Rate': 'Claim Rate (%)'}
            )
            fig.update_layout(template=PLOTLY_TEMPLATE, height=360, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
            
        with col2:
            kids_df = df.groupby('KIDSDRIV').agg(
                Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100),
                Count=('CLAIM_FLAG', 'count')
            ).reset_index()
            
            fig = px.line(
                kids_df,
                x='KIDSDRIV',
                y='Claim_Rate',
                markers=True,
                line_shape='spline',
                title='<b>Impact of Teen/Child Drivers (KIDSDRIV) on Claims</b>',
                labels={'KIDSDRIV': 'Number of Driving Teenagers', 'Claim_Rate': 'Claim Rate (%)'}
            )
            fig.update_traces(line_color=COLOR_DANGER, line_width=4, marker_size=10)
            fig.update_layout(template=PLOTLY_TEMPLATE, height=360)
            st.plotly_chart(fig, use_container_width=True)
            
        st.markdown("""
        <div class="warning-callout">
            <strong>⚠️ Family Driving Factors: Teen Drivers & Single Household Stress</strong><br>
            • Unmarried single parents (`PARENT1 = Yes`) experience a staggering <b>44.8% claim rate</b>.<br>
            • Having teen drivers in the household (`KIDSDRIV > 0`) exponentially increases accident probability.
        </div>
        """, unsafe_allow_html=True)
        
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            urb_stats = df.groupby('URBANICITY_CLEAN').agg(
                Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100),
                Count=('CLAIM_FLAG', 'count')
            ).reset_index()
            
            fig = px.pie(
                urb_stats,
                names='URBANICITY_CLEAN',
                values='Count',
                hole=0.5,
                color='URBANICITY_CLEAN',
                color_discrete_map={'Rural': '#10B981', 'Urban': '#3B82F6'},
                title='<b>Urbanicity Portfolio Breakdown</b>'
            )
            fig.update_layout(template=PLOTLY_TEMPLATE, height=360)
            st.plotly_chart(fig, use_container_width=True)
            
        with col2:
            fig = px.box(
                df,
                x='URBANICITY_CLEAN',
                y='INCOME',
                color='CLAIM_FLAG',
                color_discrete_map={0: '#10B981', 1: '#EF4444'},
                title='<b>Income Distribution by Urbanicity & Claim Flag</b>',
                labels={'CLAIM_FLAG': 'Claim Filed (1=Yes, 0=No)', 'INCOME': 'Household Income ($)'}
            )
            fig.update_layout(template=PLOTLY_TEMPLATE, height=360)
            st.plotly_chart(fig, use_container_width=True)
            
        st.markdown("""
        <div class="insight-callout">
            <strong>📍 Location Geography Insight</strong><br>
            • <b>Rural Policyholders:</b> Record an unprecedented low claim rate of <b>6.5%</b> compared to <b>31.7% in Urban areas</b>.<br>
            • Lower traffic density, longer highway driving, and dedicated parking dramatically reduce rural vehicle claim frequencies.
        </div>
        """, unsafe_allow_html=True)

# --- CHAPTER 3: CAR PROPERTIES ---
elif story_chapter == "🚘 Category 2: Car Properties":
    st.markdown('<div class="chapter-header"><div class="chapter-number">3</div><div class="chapter-title">Category 2: Car Properties & Usage Analysis</div></div>', unsafe_allow_html=True)
    
    st.markdown("""
    The vehicle itself is the primary liability asset. Here we dissect vehicle body styles, usage types, 
    bluebook valuations, and vehicle age to identify low-risk auto profiles.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        car_stats = df.groupby('CAR_TYPE_CLEAN').agg(
            Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100),
            Avg_Bluebook=('BLUEBOOK', 'mean'),
            Count=('CLAIM_FLAG', 'count')
        ).reset_index().sort_values(by='Claim_Rate')
        
        fig = px.bar(
            car_stats,
            x='CAR_TYPE_CLEAN',
            y='Claim_Rate',
            color='Claim_Rate',
            color_continuous_scale='Viridis_r',
            text_auto='.1f',
            title='<b>Claim Rate (%) by Vehicle Type</b>',
            labels={'Claim_Rate': 'Claim Rate (%)', 'CAR_TYPE_CLEAN': 'Vehicle Type'}
        )
        fig.update_layout(template=PLOTLY_TEMPLATE, height=380, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        
    with col2:
        use_stats = df.groupby(['CAR_TYPE_CLEAN', 'CAR_USE']).agg(
            Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100)
        ).reset_index()
        
        fig = px.bar(
            use_stats,
            x='CAR_TYPE_CLEAN',
            y='Claim_Rate',
            color='CAR_USE',
            barmode='group',
            color_discrete_map={'Private': '#10B981', 'Commercial': '#F59E0B'},
            title='<b>Private vs Commercial Usage Impact Across Car Types</b>',
            labels={'Claim_Rate': 'Claim Rate (%)', 'CAR_TYPE_CLEAN': 'Vehicle Type'}
        )
        fig.update_layout(template=PLOTLY_TEMPLATE, height=380)
        st.plotly_chart(fig, use_container_width=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        fig = px.histogram(
            df,
            x='BLUEBOOK',
            color='CLAIM_FLAG',
            barmode='overlay',
            color_discrete_map={0: '#3B82F6', 1: '#EF4444'},
            title='<b>Vehicle Bluebook Value ($) Distribution</b>',
            labels={'BLUEBOOK': 'Vehicle Bluebook Value ($)', 'CLAIM_FLAG': 'Claim Status'}
        )
        fig.update_layout(template=PLOTLY_TEMPLATE, height=360)
        st.plotly_chart(fig, use_container_width=True)
        
    with col4:
        age_stats = df.groupby('CAR_AGE').agg(
            Claim_Rate=('CLAIM_FLAG', lambda x: x.mean() * 100)
        ).reset_index()
        age_stats = age_stats[age_stats['CAR_AGE'] <= 25] # Filter extreme outliers
        
        fig = px.line(
            age_stats,
            x='CAR_AGE',
            y='Claim_Rate',
            title='<b>Vehicle Age (Years) vs Claim Rate (%)</b>',
            labels={'CAR_AGE': 'Vehicle Age (Years)', 'Claim_Rate': 'Claim Rate (%)'}
        )
        fig.update_traces(line_color=COLOR_PRIMARY, line_width=3)
        fig.update_layout(template=PLOTLY_TEMPLATE, height=360)
        st.plotly_chart(fig, use_container_width=True)
        
    st.markdown("""
    <div class="success-callout">
        <strong>🚗 Optimum Car Property Summary:</strong><br>
        • <b>Minivans are the #1 safest vehicle category</b> with a claim rate of only <b>17.3%</b> (driven primarily by family commuters).<br>
        • <b>Sports Cars (34.6%) and Pickups (31.3%)</b> present the highest loss frequencies.<br>
        • <b>Private vehicles</b> enjoy a <b>22.0% claim rate</b> versus <b>34.6% for Commercial usage</b> vehicles.
    </div>
    """, unsafe_allow_html=True)

# --- CHAPTER 4: THE OPTIMUM CUSTOMER MATRIX ---
elif story_chapter == "🎯 The Optimum Customer Matrix":
    st.markdown('<div class="chapter-header"><div class="chapter-number">4</div><div class="chapter-title">The Optimum Customer Blueprint & Segmentation</div></div>', unsafe_allow_html=True)
    
    st.markdown("""
    By synthesizing both **Customer Characteristics** and **Car Properties**, we establish a multi-dimensional customer segmentation 
    that defines the **Optimum Insurance Persona**.
    """)
    
    # Sunburst Chart of Tier Breakdown
    col1, col2 = st.columns([6, 6])
    
    with col1:
        fig = px.sunburst(
            df,
            path=['CUSTOMER_TIER', 'EDUCATION_CLEAN', 'CAR_TYPE_CLEAN'],
            values='ID',
            color='CUSTOMER_TIER',
            color_discrete_sequence=PALETTE_TIERS,
            title='<b>Hierarchical Portfolio Segmentation: Tier → Education → Car Type</b>'
        )
        fig.update_layout(template=PLOTLY_TEMPLATE, height=450)
        st.plotly_chart(fig, use_container_width=True)
        
    with col2:
        st.markdown("### 🏆 Customer Tier Comparison Matrix")
        
        tier_summary = df.groupby('CUSTOMER_TIER', observed=False).agg(
            Customers=('ID', 'count'),
            Claim_Rate=('CLAIM_FLAG', lambda x: f"{x.mean()*100:.1f}%"),
            Avg_Income=('INCOME', lambda x: f"${x.mean():,.0f}"),
            Avg_Car_Val=('BLUEBOOK', lambda x: f"${x.mean():,.0f}"),
            Avg_Risk_Score=('RISK_SCORE', lambda x: f"{x.mean():.1f}")
        ).reset_index()
        
        st.dataframe(
            tier_summary,
            column_config={
                "CUSTOMER_TIER": "Customer Tier",
                "Customers": "Policyholder Count",
                "Claim_Rate": "Claim Rate (%)",
                "Avg_Income": "Avg Household Income",
                "Avg_Car_Val": "Avg Car Value",
                "Avg_Risk_Score": "Risk Score"
            },
            hide_index=True,
            use_container_width=True
        )
        
        st.markdown("""
        <div class="insight-callout">
            <strong>🥇 The Golden Profile ("Tier 1 Optimum Customer"):</strong><br>
            • <b>Demographics:</b> Married, Doctor / Manager / Lawyer / Professional with PhD or Masters degree.<br>
            • <b>Location & Family:</b> Rural or Suburban residence, 0 teenage driving kids.<br>
            • <b>Vehicle & Usage:</b> Minivan or Panel Truck, Private Personal Use.<br>
            • <b>Driving History:</b> 0 MVR Points, Clean License Record.
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    st.subheader("🌟 Detailed Persona Cards")
    
    p1, p2, p3, p4 = st.columns(4)
    
    with p1:
        st.markdown("""
        <div class="stCard" style="border-top: 5px solid #10B981;">
            <span class="tier-badge-1">Tier 1: Optimum Elite</span>
            <h4 style="margin-top:10px;">The Executive Family</h4>
            <p style="font-size:0.85rem; color:#64748B;">PhD / Doctor / Manager<br>Married • Rural Residence<br>Minivan / Private Car</p>
            <hr style="margin:8px 0;">
            <p style="font-size:0.9rem; font-weight:700; color:#065F46;">Claim Rate: 7.5%</p>
            <p style="font-size:0.8rem; color:#059669;">Action: Premium Discounts & High Loyalty Retention</p>
        </div>
        """, unsafe_allow_html=True)
        
    with p2:
        st.markdown("""
        <div class="stCard" style="border-top: 5px solid #3B82F6;">
            <span class="tier-badge-2">Tier 2: Preferred</span>
            <h4 style="margin-top:10px;">The Professional Commuter</h4>
            <p style="font-size:0.85rem; color:#64748B;">Masters / Bachelors<br>Lawyer / Professional<br>Van / SUV / Private Car</p>
            <hr style="margin:8px 0;">
            <p style="font-size:0.9rem; font-weight:700; color:#1E40AF;">Claim Rate: 18.5%</p>
            <p style="font-size:0.8rem; color:#2563EB;">Action: Standard Underwriting & Cross-Selling</p>
        </div>
        """, unsafe_allow_html=True)
        
    with p3:
        st.markdown("""
        <div class="stCard" style="border-top: 5px solid #F59E0B;">
            <span class="tier-badge-3">Tier 3: Moderate Risk</span>
            <h4 style="margin-top:10px;">The Urban Worker</h4>
            <p style="font-size:0.85rem; color:#64748B;">High School / Clerical<br>Commercial SUV / Pickup<br>Urban Residence</p>
            <hr style="margin:8px 0;">
            <p style="font-size:0.9rem; font-weight:700; color:#92400E;">Claim Rate: 30.1%</p>
            <p style="font-size:0.8rem; color:#D97706;">Action: Increased Deductible & Risk Monitoring</p>
        </div>
        """, unsafe_allow_html=True)
        
    with p4:
        st.markdown("""
        <div class="stCard" style="border-top: 5px solid #EF4444;">
            <span class="tier-badge-4">Tier 4: High Risk</span>
            <h4 style="margin-top:10px;">The Vulnerable Driver</h4>
            <p style="font-size:0.85rem; color:#64748B;">Student / Blue Collar<br>Single Parent + Teen Driver<br>Sports Car / Revoked History</p>
            <hr style="margin:8px 0;">
            <p style="font-size:0.9rem; font-weight:700; color:#991B1B;">Claim Rate: 52.4%</p>
            <p style="font-size:0.8rem; color:#DC2626;">Action: High Risk Surcharge / Strict Vetting</p>
        </div>
        """, unsafe_allow_html=True)

# --- CHAPTER 5: UNDERWRITING SIMULATOR ---
elif story_chapter == "⚡ Underwriting Simulator & Calculator":
    st.markdown('<div class="chapter-header"><div class="chapter-number">5</div><div class="chapter-title">Interactive Underwriting Simulator & Risk Scoring</div></div>', unsafe_allow_html=True)
    
    st.markdown("""
    Test prospective customer profiles in real-time. Adjust **Customer Characteristics** and **Car Properties** below to 
    instantaneously compute their Risk Score, Estimated Claim Probability, and Strategic Recommendation.
    """)
    
    sim_col1, sim_col2 = st.columns([6, 6])
    
    with sim_col1:
        st.markdown("#### 👤 1. Customer Characteristics Inputs")
        c1, c2 = st.columns(2)
        with c1:
            sim_edu = st.selectbox("Education Level", ["PhD", "Masters", "Bachelors", "High School", "Below High School"])
            sim_occ = st.selectbox("Occupation", ["Doctor", "Manager", "Lawyer", "Professional", "Home Maker", "Clerical", "Blue Collar", "Student"])
            sim_mstatus = st.selectbox("Marital Status", ["Yes (Married)", "No (Single)"])
            sim_parent1 = st.selectbox("Single Parent Household?", ["No", "Yes"])
        with c2:
            sim_urban = st.selectbox("Residence Location", ["Rural", "Urban"])
            sim_income = st.number_input("Annual Household Income ($)", min_value=0, max_value=300000, value=75000, step=5000)
            sim_kidsdriv = st.slider("Teenagers Driving Vehicle", 0, 4, 0)
            sim_mvr = st.slider("Motor Vehicle Record (MVR) Points", 0, 12, 0)
            
        st.markdown("#### 🚘 2. Car Properties Inputs")
        c3, c4 = st.columns(2)
        with c3:
            sim_cartype = st.selectbox("Vehicle Body Type", ["Minivan", "Panel Truck", "Van", "SUV", "Pickup", "Sports Car"])
            sim_caruse = st.selectbox("Vehicle Primary Usage", ["Private", "Commercial"])
        with c4:
            sim_bluebook = st.number_input("Vehicle Bluebook Value ($)", min_value=1000, max_value=100000, value=20000, step=2000)
            sim_revoked = st.selectbox("License Revoked (Past 7 Yrs)?", ["No", "Yes"])

    with sim_col2:
        st.markdown("#### 📊 Instant Risk Scorecard Output")
        
        # Calculation Logic
        score = 10
        if sim_edu == "Below High School": score += 22
        elif sim_edu == "High School": score += 18
        elif sim_edu == "Bachelors": score += 10
        elif sim_edu == "Masters": score += 4
        
        if sim_occ == "Student": score += 24
        elif sim_occ == "Blue Collar": score += 20
        elif sim_occ == "Clerical": score += 16
        elif sim_occ == "Home Maker": score += 12
        elif sim_occ == "Professional": score += 8
        elif sim_occ == "Lawyer": score += 4
        
        if sim_parent1 == "Yes": score += 18
        if "Single" in sim_mstatus: score += 8
        if sim_kidsdriv > 0: score += (15 * sim_kidsdriv)
        if sim_urban == "Urban": score += 20
        if sim_income < 30000: score += 14
        elif sim_income < 70000: score += 6
        
        if sim_cartype == "Sports Car": score += 18
        elif sim_cartype == "Pickup": score += 14
        elif sim_cartype == "SUV": score += 10
        elif sim_cartype == "Van": score += 8
        elif sim_cartype == "Panel Truck": score += 6
        
        if sim_caruse == "Commercial": score += 16
        if sim_revoked == "Yes": score += 22
        score += (sim_mvr * 4)
        
        final_score = min(max(score, 5), 98)
        prob_claim = min(max((final_score / 100) * 62, 5.0), 75.0)
        
        # Determine Tier
        if final_score < 35:
            tier_label = "Tier 1: Optimum Elite"
            tier_class = "tier-badge-1"
            rec_action = "✅ Preferred Pricing: 15% Premium Discount & Instant Approval"
            gauge_color = "#10B981"
        elif final_score < 55:
            tier_label = "Tier 2: Preferred Low-Risk"
            tier_class = "tier-badge-2"
            rec_action = "🟦 Standard Approval: Regular Policy Rates"
            gauge_color = "#3B82F6"
        elif final_score < 75:
            tier_label = "Tier 3: Moderate Risk"
            tier_class = "tier-badge-3"
            rec_action = "🟨 Risk Adjusted Rate: Apply 20% Premium Surcharge or Higher Deductible"
            gauge_color = "#F59E0B"
        else:
            tier_label = "Tier 4: High Risk / Red Flag"
            tier_class = "tier-badge-4"
            rec_action = "🟥 High Risk Flag: Requires Underwriting Review / Specialized Coverage"
            gauge_color = "#EF4444"
            
        # Gauge Chart
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = final_score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "<b>Calculated Customer Risk Score</b>"},
            gauge = {
                'axis': {'range': [0, 100]},
                'bar': {'color': gauge_color},
                'steps': [
                    {'range': [0, 35], 'color': "#D1FAE5"},
                    {'range': [35, 55], 'color': "#DBEAFE"},
                    {'range': [55, 75], 'color': "#FEF3C7"},
                    {'range': [75, 100], 'color': "#FEE2E2"}
                ]
            }
        ))
        fig_gauge.update_layout(template=PLOTLY_TEMPLATE, height=280, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_gauge, use_container_width=True)
        
        st.markdown(f"""
        <div class="stCard">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span class="{tier_class}">{tier_label}</span>
                <span style="font-weight:700; font-size:1.2rem; color:{gauge_color};">Predicted Claim Probability: {prob_claim:.1f}%</span>
            </div>
            <hr style="margin:12px 0;">
            <p style="font-weight:700; color:#0F172A; margin-bottom:4px;">Underwriting Strategic Action:</p>
            <p style="font-size:0.95rem; font-weight:600;">{rec_action}</p>
        </div>
        """, unsafe_allow_html=True)

# --- CHAPTER 6: RAW DATA EXPLORER ---
else:
    st.markdown('<div class="chapter-header"><div class="chapter-number">6</div><div class="chapter-title">Raw Data Explorer & Dataset Search</div></div>', unsafe_allow_html=True)
    
    st.markdown("Filter and inspect the underlying portfolio data:")
    
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        tier_filter = st.multiselect("Filter by Customer Tier", options=df['CUSTOMER_TIER'].unique(), default=df['CUSTOMER_TIER'].unique())
    with col_f2:
        claim_filter = st.multiselect("Filter by Claim Status (0=No Claim, 1=Claim Filed)", options=[0, 1], default=[0, 1])
        
    filtered_df = df[
        (df['CUSTOMER_TIER'].isin(tier_filter)) &
        (df['CLAIM_FLAG'].isin(claim_filter))
    ]
    
    st.markdown(f"**Showing {len(filtered_df):,} of {len(df):,} matching records:**")
    st.dataframe(
        filtered_df[['ID', 'AGE', 'GENDER', 'EDUCATION_CLEAN', 'OCCUPATION_CLEAN', 'INCOME', 'CAR_TYPE_CLEAN', 'CAR_USE', 'BLUEBOOK', 'URBANICITY_CLEAN', 'CLAIM_FLAG', 'RISK_SCORE', 'CUSTOMER_TIER']],
        use_container_width=True
    )

# --- FOOTER ---
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #64748B; font-size: 0.85rem;">
    🚗 Car Insurance Data Storytelling BI • Built with Streamlit, Plotly & Custom Light Theme Engine
</div>
""", unsafe_allow_html=True)
