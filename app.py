import dash
from dash import html, dcc, Input, Output
import pandas as pd
import numpy as np
import json
import logging

from profiler import DataProfiler
from alerting import AlertRule, AlertEngine
from router import RoleRouter
from renderer import DashboardRenderer

logging.basicConfig(level=logging.INFO)

# --- 1. Simulate Data ---
np.random.seed(42)
df = pd.DataFrame({
    "timestamp": pd.date_range(start="2023-01-01", periods=100, freq="D"),
    "revenue": np.random.normal(1000, 200, 100),
    "region": np.random.choice(["NA", "EU", "APAC"], 100),
    "status": np.random.choice(["success", "failed", "pending"], 100, p=[0.8, 0.1, 0.1])
})

# Ensure the revenue column doesn't have negative for realistic plotting (optional but good practice)
df["revenue"] = np.where(df["revenue"] < 0, 0, df["revenue"])

# --- 2. Profile Data ---
profiler = DataProfiler(df)
profile = profiler.generate_profile()
logging.info("Data Profile Generated.")

# --- 3. Evaluate Alerts ---
rules = [
    AlertRule(metric="revenue", condition="<", threshold=200, severity="HIGH"),
    AlertRule(metric="revenue", condition="anomaly", threshold=2.0, severity="MEDIUM")
]
engine = AlertEngine(rules)
alerts = engine.evaluate(df)
if alerts:
    logging.warning(f"Generated Alerts: {alerts}")

# --- 4. Load Schema ---
with open("schema.json", "r") as f:
    schema = json.load(f)

# --- 5. Init Dash App ---
app = dash.Dash(__name__)

app.layout = html.Div([
    html.Div([
        html.Label("Select User Role: ", style={"marginRight": "10px", "fontWeight": "bold", "fontFamily": "sans-serif"}),
        dcc.Dropdown(
            id='role-dropdown',
            options=[
                {'label': 'Admin (Global)', 'value': 'admin'},
                {'label': 'Analyst (EU)', 'value': 'analyst_eu'},
                {'label': 'Support (APAC)', 'value': 'support_apac'}
            ],
            value='admin',
            style={"width": "300px", "display": "inline-block"}
        ),
    ], style={"padding": "20px", "backgroundColor": "#fff", "borderBottom": "1px solid #ccc"}),
    
    html.Div(id='dashboard-content')
])

@app.callback(
    Output('dashboard-content', 'children'),
    Input('role-dropdown', 'value')
)
def update_dashboard(selected_role_key):
    contexts = {
        'admin': {"user_id": 1, "role": "admin", "region": "GLOBAL"},
        'analyst_eu': {"user_id": 2, "role": "analyst", "region": "EU"},
        'support_apac': {"user_id": 3, "role": "support", "region": "APAC"}
    }
    context = contexts.get(selected_role_key)
    
    router = RoleRouter(context)
    renderer = DashboardRenderer(df, schema)
    
    return router.route_dashboard(renderer)


if __name__ == "__main__":
    app.run(debug=True, port=8050)
