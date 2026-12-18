import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from streamlit_folium import st_folium
from math import radians, cos, sin, asin, sqrt
import folium 

# How to run a project: streamlit run app.py
# st.subheader('xxx:')
# st.header('xxx:')

st.title('Project')

############ FILTERING ACCELERATION (Y-AXIS)
st.subheader('Filtering the y-component of acceleration data:')





############ MAP PART
st.subheader('Map image:')

df=pd.read_csv('./Data/Location.csv')

# remove the start where the app was initialized (first 2 minutes)
df = df[df['Time (s)'] >= 120]
# remove inaccurate gps point
df = df[df['Horizontal Accuracy (m)'] < 10].reset_index(drop=True)

# latitude (taken from recorded data)
lat1 = df['Latitude (°)'].mean()
# longtitude (taken from recorded data)
lon1 = df['Longitude (°)'].mean()

# map
my_map = folium.Map(location=[lat1, lon1], zoom_start=16)

# route
folium.PolyLine(df[['Latitude (°)', 'Longitude (°)']], color='blue', weight=3.5, opacity=1).add_to(my_map)

st_folium(my_map, width=900, height=600)

# Haverinen's formula
def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt (a))
    r = 6371
    return c * r

# distances between successive points
df['distance_calc'] = np.zeros(len(df))

for i in range(len(df)-1):
    lon_1 = df['Longitude (°)'][i]
    lon_2 = df['Longitude (°)'][i+1]
    lat_1 = df['Latitude (°)'][i]
    lat_2 = df['Latitude (°)'][i+1]
    df.loc[i+1, 'distance_calc'] = haversine(lon_1, lat_1, lon_2, lat_2)

# the whole route (for graph)
df['total_distance'] = df['distance_calc'].cumsum()

# calculate the values (total distance, time, average speed)
total_km = df['total_distance'].iloc[-1]
total_time = df['Time (s)'].iloc[-1] - df['Time (s)'].iloc[0]
avg_speed = total_km * 1000 / total_time
total_m = total_km * 1000

# count speed (m/s) between points
df['dt'] = df['Time (s)'].diff()
df['speed_calc'] = df['distance_calc'] * 1000 / df['dt']
df['speed_calc'] = df['speed_calc'].fillna(0)

############ INFO PRINTING

st.subheader('Results:')
st.write('Total distance (km):', round(total_km, 3))
st.write('Total distance (m):', round(total_m))
st.write('Time (s):', round(total_time, 1))
st.write('Time (min):', round(total_time/60, 1))
st.write('Average speed (m/s):', round(avg_speed, 2))
st.write('Average speed  (km/h):', round(avg_speed * 3.6, 2))
st.write('Step count calculated using filtering (steps):')
st.write('Step count calculated using Fourier analysis (steps):')
st.write('Step length (cm):')
