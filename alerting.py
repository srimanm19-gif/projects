from typing import List
import pandas as pd

class AlertRule:
    def __init__(self, metric: str, condition: str, threshold: float, severity: str):
        self.metric = metric
        self.condition = condition
        self.threshold = threshold
        self.severity = severity

class AlertEngine:
    def __init__(self, rules: List[AlertRule]):
        self.rules = rules
        
    def evaluate(self, data: pd.DataFrame) -> List[dict]:
        alerts = []
        for rule in self.rules:
            if 'timestamp' in data.columns:
                # Assuming timestamp is a datetime column
                daily = data.groupby(data['timestamp'].dt.date)[rule.metric].sum()
                
                if rule.condition == '>':
                    breaches = daily[daily > rule.threshold]
                elif rule.condition == '<':
                    breaches = daily[daily < rule.threshold]
                elif rule.condition == 'anomaly':
                    z_scores = (daily - daily.mean()) / daily.std()
                    breaches = daily[abs(z_scores) > rule.threshold] 
                    
                for index, value in breaches.items():
                    alerts.append({
                        "timestamp": str(index),
                        "metric": rule.metric,
                        "value": value,
                        "severity": rule.severity,
                        "message": f"Rule breached: {rule.metric} {rule.condition} {rule.threshold}"
                    })
        return alerts
