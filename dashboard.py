# Import required libraries
import random
import csv
import winsound  # For default beep alarm
from dash import Dash, dcc, html
from dash.dependencies import Output, Input

# Initialize Dash app
app = Dash(__name__)
app.title = "Site Safety Monitoring Dashboard"

# File to store data
CSV_FILE = 'site_data.csv'

# Initialize CSV header if file doesn't exist
try:
    with open(CSV_FILE, 'x', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["temperature", "humidity", "air_quality", "worker_safety", "alerts"])
        writer.writeheader()
except FileExistsError:
    pass

# Function to simulate sensor data
def generate_data():
    temperature = random.randint(25, 45)
    humidity = random.randint(30, 70)
    air_quality = random.choice(["Good", "Moderate", "Poor"])
    worker_safety = random.choice(["Safe", "Unsafe"])
    
    # Check for unsafe conditions
    alerts = []
    if temperature > 40:
        alerts.append("High Temperature!")
    if worker_safety == "Unsafe":
        alerts.append("Worker Unsafe!")
    
    # Trigger beep alarm if any alert exists
    if alerts:
        try:
            winsound.Beep(1000, 700)
        except:
            print("Cannot play sound on this system.")
    
    # Prepare data dictionary
    data = {
        "temperature": temperature,
        "humidity": humidity,
        "air_quality": air_quality,
        "worker_safety": worker_safety,
        "alerts": ", ".join(alerts)
    }
    
    # Append data to CSV
    with open(CSV_FILE, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data.keys())
        writer.writerow(data)
    
    return data

# Layout of the dashboard
app.layout = html.Div([
    html.H1("Site Safety Monitoring Dashboard", style={'textAlign': 'center'}),
    html.Div(id='alert-box', style={'color': 'red', 'fontWeight': 'bold', 'fontSize': 20}),
    
    # Charts as bar charts for lightweight performance
    dcc.Graph(id='temperature-chart'),
    dcc.Graph(id='humidity-chart'),
    dcc.Graph(id='air-quality-chart'),
    dcc.Graph(id='worker-safety-chart'),
    
    # Update interval (every 10 seconds)
    dcc.Interval(id='interval-component', interval=10000, n_intervals=0)
])

# Callback to update charts and alerts
@app.callback(
    [Output('temperature-chart', 'figure'),
     Output('humidity-chart', 'figure'),
     Output('air-quality-chart', 'figure'),
     Output('worker-safety-chart', 'figure'),
     Output('alert-box', 'children')],
    [Input('interval-component', 'n_intervals')]
)
def update_dashboard(n):
    data = generate_data()
    
    # Temperature chart
    temp_fig = {
        'data': [{'x': ['Temperature'], 'y': [data['temperature']], 'type': 'bar', 'name': 'Temperature'}],
        'layout': {'title': 'Temperature (°C)', 'yaxis': {'range': [20, 50]}}
    }
    
    # Humidity chart
    hum_fig = {
        'data': [{'x': ['Humidity'], 'y': [data['humidity']], 'type': 'bar', 'name': 'Humidity'}],
        'layout': {'title': 'Humidity (%)', 'yaxis': {'range': [20, 80]}}
    }
    
    # Air quality chart
    aq_fig = {
        'data': [{'x': [data['air_quality']], 'y': [1], 'type': 'bar', 'name': 'Air Quality'}],
        'layout': {'title': 'Air Quality', 'yaxis': {'visible': False}}
    }
    
    # Worker safety chart
    ws_fig = {
        'data': [{'x': [data['worker_safety']], 'y': [1], 'type': 'bar', 'name': 'Worker Safety'}],
        'layout': {'title': 'Worker Safety', 'yaxis': {'visible': False}}
    }
    
    # Alerts text
    alert_text = data['alerts'] if data['alerts'] else "All conditions normal."
    
    return temp_fig, hum_fig, aq_fig, ws_fig, alert_text

# Run the Dash app (optimized for Dash v3)
if __name__ == '__main__':
    print("Dashboard running at http://127.0.0.1:8050/")
    app.run(debug=False)
