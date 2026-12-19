# PSO_MV/descubridor_pysr.py
import numpy as np
import logging
from logica import rutas
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)

def descubrir_ecuacion(X, y, timeout_seg=60):
    """
    Usa PySR para descubrir la ecuación que mejor se ajusta a los datos.
    Escala los datos internamente para estabilizar el algoritmo evolutivo.
    Devuelve una lista de diccionarios con las mejores ecuaciones.
    """
    try:
        from pysr import PySRRegressor
    except ImportError:
        raise ImportError("PySR no está instalado. Ejecuta: uv add pysr")

    # --- 1. Escalar los datos ---
    # Esto evita que Julia colapse si hay valores muy grandes o muy dispares.
    scaler_x = StandardScaler()
    scaler_y = StandardScaler()
    
    X_scaled = scaler_x.fit_transform(X)
    # PySR espera y como un array 1D
    y_scaled = scaler_y.fit_transform(y.reshape(-1, 1)).ravel()

    logger.info(f"Iniciando búsqueda simbólica con PySR (timeout={timeout_seg}s)...")
    
    # --- 2. Configuración de PySR ---
    modelo = PySRRegressor(
        niterations=100,
        binary_operators=["+", "-", "*", "/"],
        unary_operators=["sin", "cos", "exp", "log", "sqrt"],
        maxsize=20,
        timeout_in_seconds=timeout_seg,
        progress=False,
        model_selection="best",
        random_state=42,
        output_directory=str(rutas.carpeta_resultados_pso() / "pysr_outputs")
    )
    
    # --- 3. Entrenar con los datos escalados ---
    modelo.fit(X_scaled, y_scaled)
    
    # --- 4. Extraer el Pareto front ---
    mejores = modelo.equations_.sort_values("loss").head(5)
    
    resultados = []
    for _, fila in mejores.iterrows():
        resultados.append({
            'ecuacion': str(fila['equation']),
            'error': float(fila['loss']), # Este error está en la escala normalizada
            'complejidad': int(fila['complexity'])
        })
        
    logger.info(f"PySR finalizó. Se encontraron {len(resultados)} ecuaciones.")
    return resultados