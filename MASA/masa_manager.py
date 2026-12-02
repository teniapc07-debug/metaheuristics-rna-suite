import pandas as pd
import numpy as np
import os
from .gpr_surrogate import GPRSurrogate

class MASAManager:
    def __init__(self, surrogate_model: GPRSurrogate):
        self.model = surrogate_model

    def _load_file(self, filepath):
        ext = os.path.splitext(filepath)[1].lower()
        if ext == '.csv':
            return pd.read_csv(filepath)
        elif ext in ['.xls', '.xlsx']:
            return pd.read_excel(filepath)
        else:
            raise ValueError(f"Formato no soportado: {ext}")

    def run_augmentation_pipeline(self, filepath, feature_cols, target_col, n_samples=50000, output_path="Dataset_Sintetico.csv"):
        # 1. Cargar datos
        df_real = self._load_file(filepath)
        df_clean = df_real.dropna(subset=feature_cols + [target_col])
        
        X_real = df_clean[feature_cols].values
        y_real = df_clean[target_col].values

        # 2. Calcular Bounds
        bounds = []
        for i in range(X_real.shape[1]):
            min_val = X_real[:, i].min()
            max_val = X_real[:, i].max()
            margen = (max_val - min_val) * 0.05
            bounds.append((min_val - margen, max_val + margen))

        # 3. Entrenar modelo
        self.model.fit(X_real, y_real)

        # 4. Generar datos
        X_sint, y_sint = self.model.generate_synthetic_data(n_samples, bounds)

        # 5. Construir DataFrame
        df_sint = pd.DataFrame(X_sint, columns=feature_cols)
        df_sint[target_col] = y_sint
        df_sint['es_sintetico'] = True

        # --- NUEVO: Guardar según el formato elegido ---
        ext = os.path.splitext(output_path)[1].lower()
        if ext == '.xlsx':
            df_sint.to_excel(output_path, index=False)
        else:
            # Si es cualquier otra cosa (o CSV), guardamos como CSV
            df_sint.to_csv(output_path, index=False)

        return {
            "status": "success",
            "n_synthetic_samples": n_samples,
            "output_path": output_path,
            "bounds_usados": bounds,
            "columnas": {"features": feature_cols, "target": target_col}
        }