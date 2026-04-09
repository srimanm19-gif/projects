import plotly.express as px
from dash import dcc, html
import pandas as pd

class DashboardRenderer:
    def __init__(self, data: pd.DataFrame, schema: dict):
        self.data = data
        self.schema = schema

    def render_panel(self, panel_config: dict):
        chart_type = panel_config["type"]
        config = panel_config["config"]
        plot_data = self.data.copy()
        
        if chart_type == "time_series":
            plot_data = plot_data.groupby(config["x_axis"]).agg({config["y_axis"]: config.get("aggregation", "sum")}).reset_index()
            fig = px.line(plot_data, x=config["x_axis"], y=config["y_axis"], title=panel_config["title"])
            
        elif chart_type == "bar_chart":
            plot_data = plot_data.groupby(config["x_axis"]).agg({config["y_axis"]: config.get("aggregation", "sum")}).reset_index()
            fig = px.bar(plot_data, x=config["x_axis"], y=config["y_axis"], title=panel_config["title"])
            
        elif chart_type == "pie_chart":
            plot_data = plot_data.groupby(config["dimension"]).size().reset_index(name='count')
            fig = px.pie(plot_data, names=config["dimension"], values='count', title=panel_config["title"])
            
        else:
            raise ValueError(f"Unsupported chart type: {chart_type}")
            
        fig.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=40, b=40),
            hovermode="x unified",
            title_x=0.5
        )
        return dcc.Graph(id=panel_config["id"], figure=fig)

    def build_layout(self, user_role: str):
        panels = []
        for panel in self.schema["panels"]:
            # Ensure proper handling of roles list
            allowed_roles = panel.get("allowed_roles", [])
            if user_role in allowed_roles:
                graph = self.render_panel(panel)
                width = panel.get("layout", {}).get("width", 12)
                width_pct = "100%" if width >= 12 else "50%" if width >= 6 else "33%"
                
                panel_div = html.Div(
                    graph, 
                    style={
                        "width": width_pct, 
                        "display": "inline-block", 
                        "padding": "10px", 
                        "boxSizing": "border-box",
                        "verticalAlign": "top"
                    }
                )
                panels.append(panel_div)
                
        # Empty state handling
        if not panels:
            panels = [html.Div("No panels authorized for this role.", style={"padding": "20px", "textAlign": "center"})]
                
        return html.Div([
            html.H1(self.schema.get("title", "Dashboard"), style={"textAlign": "center", "fontFamily": "sans-serif", "color": "#2c3e50"}),
            html.Div(panels, style={"display": "flex", "flexWrap": "wrap"})
        ], style={"padding": "20px", "backgroundColor": "#f4f7f6", "minHeight": "100vh"})
