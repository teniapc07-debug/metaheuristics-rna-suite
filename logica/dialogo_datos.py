# logica/dialogo_datos.py
from pathlib import Path
import numpy as np
import FreeSimpleGUI as sp

from logica import io_tablas
from PSO_MV.modelo_parametrico import crear_modelo_parametrico
from PSO_MV.funcion_objetivo import crear_funcion_objetivo_datos
from estado import estado


def abrir_dialogo_datos():
    """
    Abre el modal 'Cargar datos (Modo 1)'.
    Si el usuario acepta, deja en `estado`:
      estado.datos_X, estado.datos_y, estado.datos_metrica,
      estado.datos_modelo, estado.funcion_objetivo_datos,
      estado.datos_expr, estado.datos_d
    Devuelve el dict de resultado o None si se canceló.
    """
    # ---- Etapa 1: cargar CSV ----
    archivo = sp.popup_get_file(
        'Seleccione el archivo de datos (CSV o Excel)',
        file_types=io_tablas.filtros_lectura(),
        no_window=True,
    )
    if not archivo:
        return None
    try:
        df = io_tablas.leer_tabla(archivo)
        if df.empty:
            raise ValueError('El archivo está vacío.')
        columnas = list(df.columns)
    except Exception as exc:
        sp.popup_error(f'No se pudo leer el archivo:\n{exc}')
        return None

    # ---- Etapa 2: elegir columnas X / y ----
    layout_cols = [
        [sp.Text(f'Archivo: {Path(archivo).name}  '
                 f'({df.shape[0]} filas × {df.shape[1]} columnas)')],
        [sp.HSeparator()],
        [sp.Text('Variable dependiente (y):')],
        [sp.Combo(columnas, key='-Y-', size=(30, 1), readonly=True,
                  default_value=columnas[-1])],
        [sp.Text('Variables independientes (X):')],
        [sp.Listbox(columnas, key='-X-', size=(30, 6), select_mode='multiple',
                    default_values=columnas[:-1])],
        [sp.Text('Métrica:', size=(12, 1)),
         sp.Combo(['mse', 'rmse', 'mae'], key='-MET-', size=(10, 1),
                  readonly=True, default_value='mse')],
        [sp.Button('Siguiente', key='-OK-'), sp.Button('Cancelar')],
    ]
    w = sp.Window('Modo 1 — Datos', layout_cols, modal=True, finalize=True)
    ev, vals = w.read()
    w.close()
    if ev in (sp.WIN_CLOSED, 'Cancelar'):
        return None

    col_y = vals['-Y-']
    col_x = list(vals['-X-'] or [])
    metrica = vals['-MET-']
    if not col_y or not col_x:
        sp.popup_error('Seleccione al menos una X y una y.')
        return None
    if col_y in col_x:
        sp.popup_error('y no puede estar también en X.')
        return None
    try:
        df_clean = df.dropna(subset=col_x + [col_y])
        X = df_clean[col_x].to_numpy(dtype=float)
        y = df_clean[col_y].to_numpy(dtype=float)
    except Exception as exc:
        sp.popup_error(f'Las columnas seleccionadas no son numéricas:\n{exc}')
        return None
    if X.shape[0] < 10:
        sp.popup_error(f'Solo hay {X.shape[0]} filas válidas; se necesitan >= 10.')
        return None

    d = X.shape[1]

    # ---- Etapa 3: expresión del modelo y nº de parámetros ----
    layout_expr = [
        [sp.Text('Expresión del modelo', font=('Arial', 12, 'bold'))],
        [sp.Text(f'Datos: x1..x{d}. Parámetros optimizables: t1..tp.')],
        [sp.Text('Ejemplo: t1 * sin(t2 * x1) + t3')],
        [sp.Input(key='-EXPR-', size=(50, 1), default_text='')],
        [sp.Text('Nº de parámetros (p):', size=(18, 1)),
         sp.Input(key='-P-', size=(8, 1), default_text='3')],
        [sp.Button('Siguiente', key='-OK2-'), sp.Button('Cancelar')],
    ]
    w = sp.Window('Modo 1 — Modelo', layout_expr, modal=True, finalize=True)
    ev, vals = w.read()
    w.close()
    if ev in (sp.WIN_CLOSED, 'Cancelar'):
        return None

    expr = (vals['-EXPR-'] or '').strip()
    try:
        p = int(vals['-P-'])
        if p < 1:
            raise ValueError
    except ValueError:
        sp.popup_error('El nº de parámetros debe ser un entero >= 1.')
        return None

    # Validar parseando en seco (sin límites aún)
    try:
        crear_modelo_parametrico(expr, n_params=p, n_datos=d)
    except Exception as exc:
        sp.popup_error(f'Expresión inválida:\n{exc}')
        return None

    # ---- Etapa 4: límites de cada θ_i ----
    filas_lim = []
    for i in range(p):
        filas_lim.append([
            sp.Text(f'θ{i+1}:', size=(6, 1)),
            sp.Text('inf', size=(4, 1)),
            sp.Input(key=f'-LI-{i}-', size=(10, 1), default_text='-10'),
            sp.Text('sup', size=(4, 1)),
            sp.Input(key=f'-LS-{i}-', size=(10, 1), default_text='10'),
        ])
    layout_lim = (
        [[sp.Text(f'Límites de búsqueda para los {p} parámetros',
                  font=('Arial', 12, 'bold'))]]
        + filas_lim
        + [[sp.Text('Escalas muy dispares entre θ_i degradan la convergencia.',
                    font=('Arial', 9))],
           [sp.Button('Iniciar PSO', key='-OK3-'), sp.Button('Cancelar')]]
    )
    w = sp.Window('Modo 1 — Límites', layout_lim, modal=True, finalize=True)
    ev, vals = w.read()
    w.close()
    if ev in (sp.WIN_CLOSED, 'Cancelar'):
        return None

    lim_inf, lim_sup = [], []
    try:
        for i in range(p):
            li = float(vals[f'-LI-{i}-'])
            ls = float(vals[f'-LS-{i}-'])
            if li >= ls:
                raise ValueError(f'θ{i+1}: inf >= sup')
            lim_inf.append(li); lim_sup.append(ls)
    except (ValueError, TypeError) as exc:
        sp.popup_error(f'Límites inválidos:\n{exc}')
        return None

    # ---- Construir modelo y fitness ----
    try:
        modelo = crear_modelo_parametrico(expr, n_params=p, n_datos=d)
        fitness = crear_funcion_objetivo_datos(X, y, modelo, metrica=metrica)
    except Exception as exc:
        sp.popup_error(f'No se pudo construir el modelo:\n{exc}')
        return None

    # ---- Volcar al estado compartido ----
    estado.funcion_objetivo_datos = fitness
    estado.datos_X = X
    estado.datos_y = y
    estado.datos_metrica = metrica
    estado.datos_modelo = modelo
    estado.datos_expr = expr
    estado.datos_d = d

    estado.datos_info_texto = (
        f"Datos: {Path(archivo).name}\n"
        f"d={d}  |  p={p}  |  métrica={metrica}\n"
        f"Modelo: {expr}"
    )
    estado.nv = p
    for i in range(p):
        estado.defaults[f'pso-MIN-{i}-'] = str(lim_inf[i])
        estado.defaults[f'pso-MAX-{i}-'] = str(lim_sup[i])

    return {
        'archivo': archivo, 'X': X, 'y': y, 'metrica': metrica,
        'expr': expr, 'p': p, 'd': d,
        'lim_inf': lim_inf, 'lim_sup': lim_sup,
    }