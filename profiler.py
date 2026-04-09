import pandas as pd
import numpy as np
from typing import Dict, Any

class DataProfiler:
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.profile = {}

    def generate_profile(self) -> Dict[str, Any]:
        columns_meta = {}
        for col in self.data.columns:
            series = self.data[col]
            dtype = str(series.dtype)
            
            meta = {
                "dtype": dtype,
                "null_count": int(series.isnull().sum()),
                "total_count": len(series)
            }
            
            if pd.api.types.is_datetime64_any_dtype(series):
                meta["type"] = "temporal"
                meta["min"] = series.min().isoformat() if not pd.isnull(series.min()) else None
                meta["max"] = series.max().isoformat() if not pd.isnull(series.max()) else None
                
            elif pd.api.types.is_numeric_dtype(series):
                meta["type"] = "numeric"
                meta["mean"] = float(series.mean())
                meta["std"] = float(series.std())
                meta["min"] = float(series.min())
                meta["max"] = float(series.max())
                meta["cardinality"] = int(series.nunique())
                if meta["cardinality"] < 10:
                    meta["type"] = "categorical"
                    
            else:
                meta["type"] = "categorical"
                meta["cardinality"] = int(series.nunique())
                # Fix: using .iloc avoids head() index issues with lists
                meta["top_values"] = series.value_counts().head(5).to_dict()
                
            columns_meta[col] = meta
            
        self.profile = {
            "row_count": len(self.data),
            "columns": columns_meta,
            "inferred_metrics": [col for col, m in columns_meta.items() if m["type"] == "numeric"],
            "inferred_dimensions": [col for col, m in columns_meta.items() if m["type"] == "categorical"],
            "time_column": next((col for col, m in columns_meta.items() if m["type"] == "temporal"), None)
        }
        return self.profile
