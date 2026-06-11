import streamlit as st
import joblib
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.graph_objects as go

# 1. Page Configuration (App ko wide mode mein set karne ke liye)
st.set_page_config(page_title="California Housing Pro", layout="wide", page_icon="🏡")

# Custom CSS for Premium Look
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    div[data-testid="stMetricValue"] { font-size: 28px; color: #ff4b4b; }
    .stButton>button { width: 100%; border-radius: 8px; height: 50px; font-size: 18px; }
    </style>
""", unsafe_allow_html=True)

# 2. Model Load Karein
@st.cache_resource
def load_model():
    return joblib.load('housing_model.pkl')

model = load_model()

# Title
st.title("🏡 Advanced California Property Valuation Dashboard")
st.write("Click on the map to select a location, tweak parameters, and instantly estimate market value.")
st.divider()

# Main Layout: 2 Columns (Left: Map, Right: Inputs & Prediction)
main_col1, main_col2 = st.columns([1.2, 1])

# Initial default coordinates (San Francisco area)
default_lat = 37.7749
default_lon = -122.4194

with main_col1:
    st.subheader("📍 Select Location on Map")
    
    # Folium Map Setup
    m = folium.Map(location=[default_lat, default_lon], zoom_start=6, tiles="CartoDB dark_matter")
    
    # Callback capture karne ke liye st_folium use karte hain
    map_data = st_folium(m, width=700, height=500)
    
    # Agar user map par click kare toh coordinates update ho jayein
    if map_data and map_data.get("last_clicked"):
        clicked_lat = map_data["last_clicked"]["lat"]
        clicked_lon = map_data["last_clicked"]["lng"]
        st.success(f"Selected Location: Lat: {clicked_lat:.4f}, Lon: {clicked_lon:.4f}")
    else:
        clicked_lat = default_lat
        clicked_lon = default_lon

with main_col2:
    st.subheader("🎛️ House Features")
    
    # Inputs grouped nicely
    col_a, col_b = st.columns(2)
    with col_a:
        housing_median_age = st.slider("Age of House (Years)", 1, 52, 25)
        total_rooms = st.number_input("Total Rooms in Block", value=1500, step=50)
        total_bedrooms = st.number_input("Total Bedrooms", value=300, step=10)
    
    with col_b:
        population = st.number_input("Population in Block", value=800, step=50)
        households = st.number_input("Households / Families", value=280, step=10)
        median_income = st.slider("Median Income (in $10,000s)", 0.5, 15.0, 4.5, step=0.1)
        
    ocean_proximity = st.selectbox(
        "Ocean Proximity Category",
        options=["<1H OCEAN", "INLAND", "NEAR OCEAN", "NEAR BAY", "ISLAND"]
    )

st.divider()

# 3. Prediction & Analytics Section
st.subheader("📊 Valuation Analytics")
res_col1, res_col2 = st.columns([1, 1.5])

with res_col1:
    if st.button("🔮 Calculate Market Estimate", type="primary"):
        # Create input DataFrame
        input_data = pd.DataFrame([{
            'longitude': clicked_lon,
            'latitude': clicked_lat,
            'housing_median_age': housing_median_age,
            'total_rooms': total_rooms,
            'total_bedrooms': total_bedrooms,
            'population': population,
            'households': households,
            'median_income': median_income,
            'ocean_proximity': ocean_proximity
        }])
        
        try:
            prediction = model.predict(input_data)[0]
            
            # Display Metric Card
            st.metric(label="Estimated Median House Value", value=f"${prediction:,.2f}")
            
            # Gauge Chart by Plotly
            with res_col2:
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = prediction,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Price Range Gauge", 'font': {'size': 20}},
                    gauge = {
                        'axis': {'range': [None, 500000], 'tickwidth': 1},
                        'bar': {'color': "#ff4b4b"},
                        'steps': [
                            {'range': [0, 150000], 'color': '#1f242d'},
                            {'range': [150000, 350000], 'color': '#2a313d'},
                            {'range': [350000, 500000], 'color': '#3d4656'}
                        ],
                    }
                ))
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color': "white"})
                st.plotly_chart(fig, use_container_width=True)
                
        except Exception as e:
            st.error(f"Error in calculation: {e}")