# PSO_MV/modelo_parametrico.py
"""
Parser de modelos paramétricos para el Modo 1 (PSO sobre datos).

Convención de nombres:
  - t1, t2, ..., tp   → parámetros optimizables (el PSO los mueve)
  - x1, x2, ..., xd   → variables independientes de los datos (fijas)
"""
import ast
import numpy as np

_FUNCS = {
    'abs': np.abs, 'exp': np.exp, 'log': np.log,
    'sqrt': np.sqrt, 'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
}

_NODOS_PERMITIDOS = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
    ast.Name, ast.Call, ast.Load,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow,
    ast.USub, ast.UAdd,
)


class _Evaluador(ast.NodeVisitor):
    def __init__(self, n_params, n_datos):
        self.n_params = n_params
        self.n_datos = n_datos

    def visit_Expression(self, node):
        return self.visit(node.body)

    def visit_BinOp(self, node):
        izq = self.visit(node.left)
        der = self.visit(node.right)
        op = type(node.op)
        tabla = {
            ast.Add:  lambda X, t: izq(X, t) + der(X, t),
            ast.Sub:  lambda X, t: izq(X, t) - der(X, t),
            ast.Mult: lambda X, t: izq(X, t) * der(X, t),
            ast.Div:  lambda X, t: izq(X, t) / der(X, t),
            ast.Pow:  lambda X, t: izq(X, t) ** der(X, t),
        }
        if op not in tabla:
            raise ValueError(f'Operador no permitido: {op.__name__}')
        return tabla[op]

    def visit_UnaryOp(self, node):
        arg = self.visit(node.operand)
        if isinstance(node.op, ast.USub):
            return lambda X, t: -arg(X, t)
        if isinstance(node.op, ast.UAdd):
            return lambda X, t: +arg(X, t)
        raise ValueError('Operador unario no permitido')

    def visit_Constant(self, node):
        if not isinstance(node.value, (int, float)):
            raise ValueError(f'Constante no numérica: {node.value!r}')
        v = float(node.value)
        return lambda X, t: v

    def visit_Name(self, node):
        nombre = node.id
        if nombre.startswith('t') and nombre[1:].isdigit():
            i = int(nombre[1:]) - 1
            if not (0 <= i < self.n_params):
                raise ValueError(
                    f'Parámetro {nombre!r} fuera de rango (t1..t{self.n_params})')
            return lambda X, t: t[i]
        if nombre.startswith('x') and nombre[1:].isdigit():
            i = int(nombre[1:]) - 1
            if not (0 <= i < self.n_datos):
                raise ValueError(
                    f'Variable {nombre!r} fuera de rango (x1..x{self.n_datos})')
            return lambda X, t: X[:, i]
        raise ValueError(f'Variable desconocida: {nombre!r}')

    def visit_Call(self, node):
        if not isinstance(node.func, ast.Name):
            raise ValueError('Solo se permiten llamadas a funciones simples')
        fname = node.func.id
        if fname not in _FUNCS:
            raise ValueError(f'Función no permitida: {fname!r}')
        if len(node.args) != 1:
            raise ValueError(f'{fname}() espera 1 argumento')
        arg = self.visit(node.args[0])
        fn = _FUNCS[fname]
        return lambda X, t: fn(arg(X, t))


def crear_modelo_parametrico(expr, n_params, n_datos):
    """
    Parsea `expr` y devuelve modelo(X, theta) -> y_hat.

    Parameters
    ----------
    expr : str          expresión con t1..tp y x1..xd
    n_params : int      número de parámetros (componentes de theta)
    n_datos : int       número de variables independientes (columnas de X)

    Returns
    -------
    callable  modelo(X: (N,d), theta: (p,)) -> (N,)
    """
    if not isinstance(expr, str) or not expr.strip():
        raise ValueError('La expresión del modelo está vacía')
    if n_params < 1 or n_datos < 1:
        raise ValueError('n_params y n_datos deben ser >= 1')

    try:
        tree = ast.parse(expr, mode='eval')
    except SyntaxError as exc:
        raise ValueError(f'Expresión inválida: {exc.msg}') from exc

    for node in ast.walk(tree):
        if not isinstance(node, _NODOS_PERMITIDOS):
            raise ValueError(f'Nodo no permitido: {type(node).__name__}')

    evaluador = _Evaluador(n_params, n_datos).visit(tree)

    def modelo(X, theta):
        X = np.asarray(X, dtype=float)
        if X.ndim == 1:
            X = X[:, None]
        if X.shape[1] != n_datos:
            raise ValueError(
                f'X tiene {X.shape[1]} columnas, se esperaban {n_datos}')
        theta = np.asarray(theta, dtype=float).ravel()
        if theta.shape[0] != n_params:
            raise ValueError(
                f'theta tiene {theta.shape[0]} componentes, '
                f'se esperaban {n_params}')
        with np.errstate(invalid='ignore', divide='ignore'):
            y = evaluador(X, theta)
        return np.asarray(y, dtype=float).ravel()

    modelo.n_params = n_params
    modelo.n_datos = n_datos
    modelo.expr = expr
    return modelo

import re

def parametrizar_ecuacion(expr_pysr):
    """
    Traduce la ecuación de PySR (x0, x1, ^, flotantes) al formato de la suite
    (x1, x2, **, t1, t2...).
    """
    # 1. Traducir índices: x0 -> x1, x1 -> x2, x2 -> x3...
    def repl_x(match):
        return f"x{int(match.group(1)) + 1}"
    expr = re.sub(r'\bx(\d+)\b', repl_x, expr_pysr)

    # 2. Traducir el operador de potencia de PySR (^) a Python (**)
    expr = expr.replace('^', '**')

    # 3. Reemplazar números flotantes (ej. 2.134) por variables (t1, t2...)
    # Sustitución en UNA sola pasada: reemplazar número a número podía
    # pisar subcadenas (p. ej. procesar "2.5" con un "12.5" presente
    # corrompía la expresión: "12.5" -> "1t1").
    contador = {'i': 0}

    def _a_parametro(match):
        contador['i'] += 1
        return f"t{contador['i']}"

    nueva_expr = re.sub(r'\b\d+\.\d+\b', _a_parametro, expr)

    return nueva_expr, contador['i']

def generar_ecuacion_final(expr, theta, precision=4):
    """
    Sustituye t1, t2, ... en la expresión por los valores óptimos de theta.
    Ejemplo: 't1 * x1 + t2' con theta=[2.5, 3.0] -> '2.5000 * x1 + 3.0000'
    """
    nueva_expr = expr
    # Iteramos en orden inverso (t2 antes que t1) para evitar conflictos con t10, t11, etc.
    for i in sorted(range(len(theta)), key=lambda x: -x):
        val = round(float(theta[i]), precision)
        # Usamos regex con \b (word boundary) para no reemplazar t1 dentro de t10
        nueva_expr = re.sub(rf'\bt{i+1}\b', f'{val}', nueva_expr)
    
    return nueva_expr