# Applied Mathematics and Physics Project

## About the project

The sensors of a mobile phone can be used to study the movement of the user in many ways. The accelerometer and the gyroscope measure motion and GPS gives the location. Many simple wellness applications use acceleration data, because the sensor does not use much power and it does not need a separate permission from the user. However, it is difficult to measure the distance accurately or to estimate the energy consumption using only acceleration data.

In this project GPS data and acceleration data that were measured at the same time are analysed and the results are visualised in a Streamlit web page. The result is a kind of prototype of a sports application, which can be used to analyse the movement during training.

The application calculates

- the number of steps from filtered acceleration data,
- the number of steps from acceleration data using Fourier analysis,
- the average speed (from GPS data),
- the distance (from GPS data),
- the step length (from the number of steps and the distance),

and shows graphs of the filtered acceleration and the power spectrum, and the route on a map.

Out of the author's curiosity, some extra things were added to the project: the same walk was also recorded with an Apple Watch and an iPhone, and the results of the application were compared with their values. These extras are not part of the original assignment.

## Measurement

The data was recorded outdoors in Oulu with:

- **Phyphox** app (Linear Acceleration and Location sensors)
- **iPhone 17 Pro Max** (the phone that ran Phyphox)
- **Apple Watch Series 10** (used for comparison)

The phone was kept in the same position during the whole measurement.

- 0–2 minutes: No movement, waiting for the app to initialize (this part is removed in the analysis).
- 2–4 minutes: Slow walking, 155 steps.
- 4–6 minutes: Faster walking, 208 steps.
- 6–8 minutes: Even faster walking, 226 steps.

## Files

- `app.py` – the Streamlit application
- `Data/LinAcc.csv` – acceleration data from Phyphox
- `Data/Location.csv` – GPS data from Phyphox
- `Data from iphone and watch/` – screenshots of the same walk from Apple Watch / iPhone

## Libraries

- `streamlit` – web page
- `streamlit-folium` and `folium` – map
- `pandas` – reading and handling the data
- `numpy` – calculations and Fourier transform
- `matplotlib` – graphs
- `scipy` – low-pass Butterworth filter (`scipy.signal`)
- `math` – included in Python (Haversine formula for distance)

### Installation

```
python3 -m pip install streamlit streamlit-folium folium pandas numpy matplotlib scipy
```

## How to run

The data is read directly from GitHub, so the app can be started straight from the link:

```
python3 -m streamlit run https://raw.githubusercontent.com/ecedevere/Applied-Mathematics-and-Physics-Project/refs/heads/main/app.py
```

Or clone the repository and run it locally:

```
git clone https://github.com/ecedevere/Applied-Mathematics-and-Physics-Project.git
cd Applied-Mathematics-and-Physics-Project
streamlit run app.py
```
![Streamlit app: graphs](screenshots/1.png)