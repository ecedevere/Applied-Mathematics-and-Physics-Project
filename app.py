import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from streamlit_folium import st_folium
from math import radians, cos, sin, asin, sqrt
import folium
from scipy.signal import butter,filtfilt

# How to run a project: streamlit run app.py
# st.subheader('xxx:')
# st.header('xxx:')

st.title('📋Project:')
st.title('walking slow -> faster -> fast')

############ FILTERING ACCELERATION (Y-AXIS)
st.subheader('🔵 Filtering the y-component of acceleration data:')

acc = pd.read_csv('https://raw.githubusercontent.com/ecedevere/Applied-Mathematics-and-Physics-Project/refs/heads/main/Data/LinAcc.csv')

# remove the start where the app was initialized (first 2 minutes)
acc = acc[acc['Time (s)'] >= 120]
acc = acc.reset_index(drop=True)

# filtering using low-pass Butterworth:
def butter_lowpass_filter(data, cutoff, f_s, nyq, order):
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    y = filtfilt(b, a, data)
    return y

# parameters for filter:
# length of the data
T = acc['Time (s)'].max() - acc['Time (s)'].min() 
# number of data points
n = len(acc['Time (s)'])
# sampling frequency (assumed to be constant)
f_s = n/T
# Nyquist frequency
nyq = f_s/2
order = 3
# cut-off frequency (2.5Hz)
cutoff = 1/0.4

# which component shows walking best:
st.write('Which acceleration component shows walking best?:')
std_table = pd.DataFrame({'Standard deviation': [
    round(butter_lowpass_filter(acc['X (m/s^2)'], cutoff, f_s, nyq, order).std(), 2),
    round(butter_lowpass_filter(acc['Y (m/s^2)'], cutoff, f_s, nyq, order).std(), 2),
    round(butter_lowpass_filter(acc['Z (m/s^2)'], cutoff, f_s, nyq, order).std(), 2)]},
    index=['X', 'Y', 'Z'])
st.table(std_table)
st.write('The y-component has the biggest amplitude, so it shows the walking movement best.')

acc['acc_filt'] = butter_lowpass_filter(acc['Y (m/s^2)'], cutoff, f_s, nyq, order)

# count steps:
acc['acc_diff'] = acc['acc_filt'].diff()

cross_zero = 0
peaks = 0
for i in range(n-1): 
    if acc['acc_diff'].iloc[i]/acc['acc_diff'].iloc[i+1] < 0:
        peaks = peaks + 1
    if acc['acc_filt'].iloc[i]/acc['acc_filt'].iloc[i+1] < 0:
        cross_zero = cross_zero + 1

steps_filter = int(cross_zero / 2)

# graph of filtered acceleration
fig = plt.figure(figsize=(10, 4))
plt.plot(acc['Time (s)'], acc['acc_filt'], linewidth=0.8)
plt.xlabel('Time (s)')
plt.ylabel('Filtered a_y (m/s^2)')
plt.grid(True)
st.pyplot(fig)

############ POWER SPECTRUM (FOURIER ANALYSIS)
st.subheader('🔵 Power spectrum of the y-component:')

signal = acc['Y (m/s^2)']
t = acc['Time (s)']

N = len(signal)

# total monitoring period
time_interval = (np.max(t) - np.min(t))
# time between two measurement points
dt =time_interval/(N-1) # assume to be constant 
# fast Fourier transform (FFT)
fourier = np.fft.fft(signal,N)

# power spectrum
psd = fourier * np.conj(fourier) / N

# frequencies
freq = np.fft.fftfreq(N, dt)

# only positive frequencies
L = np.arange(1, np.floor(N/2), dtype='int')
# dominant frequency or eli step frequency
f_max = freq[L][np.argmax(psd[L].real)]

# counting steps
steps_fourier = int(round(time_interval * f_max))

# graph of the power spectrum
fig = plt.figure(figsize=(10, 4))
plt.plot(freq[L], psd[L].real)
plt.xlim(0, 6)
plt.xlabel('Frequency (Hz)')
plt.ylabel('Power')
plt.grid(True)
st.pyplot(fig)

############ MAP PART
st.subheader('🔵 Map image:')

df=pd.read_csv('https://raw.githubusercontent.com/ecedevere/Applied-Mathematics-and-Physics-Project/refs/heads/main/Data/Location.csv')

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

# count speed (m/s) between points
df['dt'] = df['Time (s)'].diff()
df['speed_calc'] = df['distance_calc'] * 1000 / df['dt']
df['speed_calc'] = df['speed_calc'].fillna(0)

############ INFO PRINTING
total_km = df['total_distance'].iloc[-1]
total_time = df['Time (s)'].iloc[-1] - df['Time (s)'].iloc[0]
avg_speed = total_km * 1000 / total_time
total_m = total_km * 1000
step_length_filter = total_m / steps_filter * 100
step_length_fourier = total_m / steps_fourier * 100

st.subheader('🔵 Results:')
st.write('Total distance (km):', round(total_km, 3))
st.write('Total distance (m):', round(total_m))
st.write('Time (s):', round(total_time, 1))
st.write('Time (min):', round(total_time/60, 1))
st.write('Average speed (m/s):', round(avg_speed, 2))
st.write('Average speed  (km/h):', round(avg_speed * 3.6, 2))
st.write('Step count calculated using filtering (steps):', round(steps_filter))
st.write('Step count calculated using Fourier analysis (steps):', round(steps_fourier ))
st.write('Step length (cm), calculated from filtered steps (cm):', round(step_length_filter))
st.write('Step length (cm), calculated from Fourier steps (cm):', round(step_length_fourier))

st.write('Difference in step count: The Fourier method uses one frequency for the entire measurement, while the filtering method takes changes in the signal over time into account')

############ COMPARISON WITH IPHONE AND APPLE WATCH
st.subheader('🔵 Comparison with iPhone and Apple Watch:')

# watch values (from the Fitness app screenshot)
watch_distance = 400
watch_time = 6 * 60 + 7
watch_speed = 1000 / (15 * 60 + 17)

comparison = pd.DataFrame({
    'Phyphox GPS (this analysis)': [f'{total_m:.0f}', f'{total_time:.0f}', f'{avg_speed:.2f}', f'{avg_speed * 3.6:.2f}'],
    'Apple Watch': [f'{watch_distance:.0f}', f'{watch_time:.0f}', f'{watch_speed:.2f}', f'{watch_speed * 3.6:.2f}']
}, index=['Distance (m)', 'Time (s)', 'Average speed (m/s)', 'Average speed (km/h)'])
st.table(comparison)

col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.image(
        'https://raw.githubusercontent.com/ecedevere/Applied-Mathematics-and-Physics-Project/refs/heads/main/Data%20from%20iphone%20and%20watch/picture_phone_watch.PNG',
        caption='Outdoor Walk recorded with Apple Watch (Fitness app on iPhone)',
        width=450
    )