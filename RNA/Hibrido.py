# Carga un modelo exportado por RNAGUI.py y devuelve una función de predicción
# lista para usarse como función objetivo del PSO.
import json
from pathlib import Path

import joblib as jb
import numpy as np
import tensorflow as tf


def cargar_funcion_prediccion(carpeta_modelo):
    """
    Carga un modelo entrenado por RNAGUI.py desde una carpeta que contiene:
      - modelo.keras
      - scaler_x.save
      - scaler_y.save
      - config.json  (nv, lim_inf, lim_sup, columnas_x, [origen])
    """
    carpeta = Path(carpeta_modelo)
    modelo_path = carpeta / 'modelo.keras'
    scaler_x_path = carpeta / 'scaler_x.save'
    scaler_y_path = carpeta / 'scaler_y.save'
    config_path = carpeta / 'config.json'

    for ruta in (modelo_path, scaler_x_path, scaler_y_path, config_path):
        if not ruta.exists():
            raise FileNotFoundError(f'No se encontró el archivo requerido: {ruta}')

    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    modelo = tf.keras.models.load_model(modelo_path)
    scaler_x = jb.load(scaler_x_path)
    scaler_y = jb.load(scaler_y_path)

    nv = int(config['nv'])
    lim_inf = [float(v) for v in config['lim_inf']]
    lim_sup = [float(v) for v in config['lim_sup']]
    origen = config.get('origen')

    def funcion_prediccion(x):
        return float(_predecir_lote(np.asarray(x, dtype=float)[None, :])[0])

    def funcion_prediccion_lote(X):
        X = np.atleast_2d(np.asarray(X, dtype=float))
        return _predecir_lote(X)   # vector de floats

    def _predecir_lote(X):
        Xs = scaler_x.transform(X)
        ys = modelo.predict(Xs, verbose=0).ravel()
        return scaler_y.inverse_transform(ys.reshape(-1, 1)).ravel()

    return funcion_prediccion, funcion_prediccion_lote, nv, lim_inf, lim_sup, origen