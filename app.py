import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Page Configuration
st.set_page_config(page_title="Global Weather App", page_icon="🌤️", layout="centered")

# Title & Description
st.title("🌍 Global Live Weather")
st.write("Duniya ke kisi bhi shehar ka mausam aur temperature dekhein (Bina kisi login ke).")

# City Search Input
city_query = st.text_input("Shehar ka naam likhein (e.g., Alwar, Delhi, London, Tokyo):", placeholder="City search karein...")

# Weather Code ko Hindi/English description mein badalne ke liye dictionary
WEATHER_CODES = {
    0: "Clear Sky (Saaf Aasman) ☀️",
    1: "Mainly Clear (Halka Saaf) 🌤️",
    2: "Partly Cloudy (Thode Baadal) ⛅",
    3: "Overcast (Ghane Baadal) ☁️",
    45: "Fog (Kohra) 🌫️",
    48: "Depositing Rime Fog (Ghana Kohra) 🌫️",
    51: "Light Drizzle (Halki Boondabandi) 🌦️",
    53: "Moderate Drizzle (Boondabandi) 🌦️",
    55: "Dense Drizzle (Tez Boondabandi) 🌧️",
    61: "Slight Rain (Halki Baarish) 🌦️",
    63: "Moderate Rain (Baarish) 🌧️",
    65: "Heavy Rain (Tez Baarish) ⛈️",
    71: "Slight Snowfall (Halki Barfbari) 🌨️",
    73: "Moderate Snowfall (Barfbari) ❄️",
    75: "Heavy Snowfall (Tez Barfbari) ❄️",
    80: "Rain Showers (Bauchhar) 🌦️",
    95: "Thunderstorm (Aandhi aur Toofan) ⛈️",
}

def search_cities(query):
    """Open-Meteo Geocoding API se matching cities dhundhta hai"""
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={query}&count=5&language=en&format=json"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json().get("results", [])
    return []

def get_weather_data(lat, lon):
    """Latitude aur Longitude se complete weather data lata hai"""
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&"
        f"current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,surface_pressure,wind_speed_10m,wind_direction_10m&"
        f"daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max&"
        f"timezone=auto"
    )
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return None

# Agar user ne kuch type kiya hai
if city_query:
    cities = search_cities(city_query)
    
    if not cities:
        st.error("❌ Koi shehar nahi mila. Kripya spelling check karein.")
    else:
        # Dropdown option taaki agar ek naam ke multiple shehar hon toh user sahi select kar sake
        city_options = {
            f"{c['name']}, {c.get('admin1', '')} ({c.get('country', '')})": c 
            for c in cities
        }
        selected_city_label = st.selectbox("Sahi shehar chunein:", list(city_options.keys()))
        selected_city = city_options[selected_city_label]

        # Weather Data Fetch karein
        weather = get_weather_data(selected_city["latitude"], selected_city["longitude"])

        if weather:
            current = weather["current"]
            daily = weather["daily"]

            st.divider()
            
            # Main Header Info
            condition = WEATHER_CODES.get(current["weather_code"], "Normal Weather 🌤️")
            st.subheader(f"📍 {selected_city_label}")
            st.caption(f"Local Timezone: {weather['timezone']} | Coordinates: {selected_city['latitude']}°N, {selected_city['longitude']}°E")

            # Big Temperature Display
            col_main1, col_main2 = st.columns([1, 2])
            with col_main1:
                st.metric(
                    label="Current Temperature", 
                    value=f"{current['temperature_2m']} °C", 
                    delta=f"Feels like {current['apparent_temperature']} °C"
                )
            with col_main2:
                st.markdown(f"### {condition}")
                st.write(f"**Max / Min Today:** {daily['temperature_2m_max'][0]}°C / {daily['temperature_2m_min'][0]}°C")

            st.divider()

            # All Weather Details Grid
            st.subheader("📊 Mausam ki Poori Jankari")
            c1, c2, c3 = st.columns(3)
            c1.metric("💧 Humidity (Nami)", f"{current['relative_humidity_2m']}%")
            c2.metric("💨 Wind Speed (Hawa)", f"{current['wind_speed_10m']} km/h")
            c3.metric("🧭 Wind Direction", f"{current['wind_direction_10m']}°")

            c4, c5, c6 = st.columns(3)
            c4.metric("🌡️ Pressure", f"{current['surface_pressure']} hPa")
            c5.metric("☔ Precipitation (Baarish)", f"{current['precipitation']} mm")
            c6.metric("☀️ Max UV Index", f"{daily['uv_index_max'][0]}")

            # Sunrise & Sunset
            sunrise_time = daily["sunrise"][0].split("T")[1]
            sunset_time = daily["sunset"][0].split("T")[1]
            st.info(f"🌅 **Sunrise:** {sunrise_time} AM  |  🌇 **Sunset:** {sunset_time} PM")

            st.divider()

            # 7-Day Forecast Table
            st.subheader("📅 Agle 7 Dinon ka Forecast")
            forecast_df = pd.DataFrame({
                "Date": daily["time"],
                "Condition": [WEATHER_CODES.get(code, "Clear") for code in daily["weather_code"]],
                "Max Temp (°C)": daily["temperature_2m_max"],
                "Min Temp (°C)": daily["temperature_2m_min"],
            })
            st.dataframe(forecast_df, use_container_width=True, hide_index=True)

            # Temperature Trend Chart
            st.subheader("📈 Temperature Graph (7 Days)")
            chart_data = forecast_df.set_index("Date")[["Max Temp (°C)", "Min Temp (°C)"]]
            st.line_chart(chart_data)



st.caption(
    "Developed by Ayan • Alwar • Solo Developer | Powered by Streamlit"
    " & Open-Meteo"
)

