import pandas as pd
from renderer import DashboardRenderer

class RoleRouter:
    def __init__(self, user_context: dict):
        self.user_context = user_context
        
    def filter_data(self, data: pd.DataFrame) -> pd.DataFrame:
        role = self.user_context.get("role")
        
        if role in ["executive", "admin"]:
            return data
            
        region_scope = self.user_context.get("region")
        if region_scope and "region" in data.columns:
            return data[data["region"] == region_scope]
            
        return data

    def route_dashboard(self, renderer: DashboardRenderer):
        role = self.user_context.get("role", "guest")
        secured_data = self.filter_data(renderer.data)
        secured_renderer = DashboardRenderer(secured_data, renderer.schema)
        return secured_renderer.build_layout(user_role=role)
