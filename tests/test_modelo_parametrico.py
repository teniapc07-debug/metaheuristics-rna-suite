# tests/test_modelo_parametrico.py
import numpy as np
from PSO_MV.modelo_parametrico import crear_modelo_parametrico
from PSO_MV.funcion_objetivo import crear_funcion_objetivo_datos
from PSO_MV.Enjambre_M import enjambre


def test_parser_basico():
    m = crear_modelo_parametrico('t1 * x1 + t2', n_params=2, n_datos=1)
    X = np.array([[0.0], [1.0], [2.0]])
    y_hat = m(X, np.array([3.0, 5.0]))
    assert np.allclose(y_hat, [5.0, 8.0, 11.0])


def test_parser_potencia_y_funciones():
    m = crear_modelo_parametrico('t1 * sin(t2 * x1) + t3',
                                 n_params=3, n_datos=1)
    X = np.linspace(-1, 1, 5).reshape(-1, 1)
    y_hat = m(X, np.array([1.0, 0.0, 2.0]))
    assert np.allclose(y_hat, [2.0] * 5)   # sin(0*x)=0 → y=2


def test_parser_rechaza_codigo_malicioso():
    for expr in ('__import__("os").system("ls")', 'eval("1")',
                 'lambda: 1', 'open("x")'):
        try:
            crear_modelo_parametrico(expr, n_params=1, n_datos=1)
        except ValueError:
            pass
        else:
            raise AssertionError(f'Debería rechazar: {expr!r}')


def test_pso_recovery_modelo_parametrico():
    rng = np.random.default_rng(0)
    N = 200
    X = rng.uniform(-3, 3, size=(N, 1))
    theta_true = np.array([2.0, 3.0, 1.0])
    modelo = crear_modelo_parametrico('t1 * x1 + t2 * x1**2 + t3',
                                     n_params=3, n_datos=1)
    y = modelo(X, theta_true) + rng.normal(0, 0.05, N)
    fitness = crear_funcion_objetivo_datos(X, y, modelo, metrica='mse')

    enj = enjambre(n_particulas=40, n_variables=3,
                   lim_inf=[-5.0] * 3, lim_sup=[5.0] * 3)
    enj.optimizar(funcion_objetivo=fitness, optimizacion='Minimización',
                  n_iteraciones=200, w_i=0.9, w_f=0.4, c1=1.5, c2=1.5,
                  parada_temprana=False,
                  carpeta_salida='./_test_modo1/test_parser')
    err = np.abs(enj.posicion_optima - theta_true)
    assert np.all(err < 0.15), f'θ*={enj.posicion_optima}, err={err}'