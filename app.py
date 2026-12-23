# app.py
import sys
import os
import tkinter.messagebox as _mb
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['ABSL_LOGGING_VERBOSITY'] = '3'
from pathlib import Path
import FreeSimpleGUI as sg

from estado import estado, OutputGUI
from ui.ui_pso import layout_pso
from ui.ui_rna import layout_rna
from ui.ui_resultados import layout_resultados
from ui.ui_masa import crear_layout_masa
from logica.masa_runner import manejar_eventos_masa
from logica import pso_runner, rna_runner
from logica.logging_config import configurar_logging
from logica import rutas

try:
    import tensorflow  # noqa: F401
except ImportError as _exc:
    _msg = str(_exc)
    if 'msvcp140' in _msg or 'DLL' in _msg or 'vcruntime' in _msg:
        _mb.showerror(
            "Componente del sistema faltante",
            "Falta el Microsoft Visual C++ Redistributable.\n\n"
            "TensorFlow lo necesita para funcionar.\n\n"
            "Descárgalo e instálalo desde:\n"
            "https://aka.ms/vc14/vc_redist.x64.exe\n\n"
            "Después de instalarlo, reinicia la aplicación."
        )
        sys.exit(1)
    else:
        # Otro error de import distinto: relanzarlo
        raise


sg.theme('DarkGrey5')

_ORDEN_TABS = ['masa-TAB-', 'rna-TAB-', 'pso-TAB-', 'res-TAB-']


def _restaurar_tab(window):
    """Vuelve a seleccionar la pestaña activa tras reconstruir la ventana.

    Sin esto, cada REBUILD enviaba al usuario a la primera pestaña
    (MASA) perdiendo el contexto en el que estaba trabajando.
    """
    try:
        idx = _ORDEN_TABS.index(estado.tab_actual)
        window['-TABS-'].Widget.select(idx)
    except Exception:
        pass


def _reconstruir(window):
    """Cierra y reconstruye la ventana conservando el contexto."""
    window.close()
    nueva = _build_window()
    sys.stdout = OutputGUI(nueva, 'res-OUTPUT-', sys.__stdout__)
    sys.stderr = OutputGUI(nueva, 'res-OUTPUT-', sys.__stderr__)
    configurar_logging(nueva, 'res-OUTPUT-')
    # Repoblar el ComboBox de modelos (la ventana nueva sale vacía)
    try:
        pso_runner.refrescar_lista_modelos(nueva)
    except Exception as exc:
        print(f"[ERROR] No se pudo refrescar la lista de modelos: {exc}")
    pso_runner.redibujar_resultados(nueva)
    if estado.historial_visible:
        pso_runner.refrescar_tabla_historial(nueva)
    return nueva


def _build_window():
    tab_masa = sg.Tab('Generador MASA (Aumento)', 
                      crear_layout_masa(), 
                      key='masa-TAB-', expand_x=True, expand_y=True)

    tab_rna = sg.Tab('Constructor RNA',
                     layout_rna(),
                     key='rna-TAB-', expand_x=True, expand_y=True)
    
    tab_pso = sg.Tab(
        'Optimizador PSO',
        layout_pso(
            nv=estado.nv,
            defaults=estado.defaults,
            rna_info=estado.rna_info_texto,
            mostrar_editar_config=estado.ruta_rna is not None,
            mostrar_reentrenar=estado.modelo_con_origen is not None,
            datos_info=estado.datos_info_texto,
            mostrar_quitar_datos=estado.funcion_objetivo_datos is not None,
            origen=('datos' if estado.funcion_objetivo_datos is not None
                    else ('rna' if estado.funcion_objetivo_rna is not None
                          else 'simb')),
        ),
        key='pso-TAB-', expand_x=True, expand_y=True,
    )

    tab_res = sg.Tab('Resultados',
                     layout_resultados(estado.historial_visible),
                     key='res-TAB-', expand_x=True, expand_y=True)

    tabs = sg.TabGroup([[tab_masa, tab_rna, tab_pso, tab_res]],
                       key='-TABS-', enable_events=True,
                       expand_x=True, expand_y=True)

    w = sg.Window('Suite PSO + RNA', [[tabs]],
                  resizable=True, finalize=True) 
    w.maximize()
    _restaurar_tab(w)
    return w

def main():
    window = _build_window()

    configurar_logging(window, 'res-OUTPUT-')
    carpeta_datos = rutas.carpeta_datos()
    print(f"[INFO] Carpeta de datos: {carpeta_datos}")
    pso_runner.refrescar_lista_modelos(window)

    sys.stdout = OutputGUI(window, 'res-OUTPUT-', sys.__stdout__)
    sys.stderr = OutputGUI(window, 'res-OUTPUT-', sys.__stderr__)

    while True:
        result = window.read()
        if result is None:
            break
        event, values = result

        if event in (sg.WIN_CLOSED, 'pso-CERRAR-', 'rna-SALIR-', '-MASA_SALIR-'):
            break

        if event == "-RNA_GO_PSO-" or event == "-PSO_GO_RES-":
            try:
                # RNA (1) -> PSO (2)
                if event == "-RNA_GO_PSO-":
                    window['-TABS-'].Widget.select(2)
                    estado.tab_actual = 'pso-TAB-'
                # PSO (2) -> RESULTADOS (3)
                elif event == "-PSO_GO_RES-":
                    window['-TABS-'].Widget.select(3)
                    estado.tab_actual = 'res-TAB-'
            except Exception as e:
                print(f"Error al cambiar de pestaña: {e}")
            continue

        if event == "-MASA_GO_PSO-":
            try:
                window['-TABS-'].Widget.select(2)
                estado.tab_actual = 'pso-TAB-'
            except Exception as e:
                print(f"Error al cambiar de pestaña: {e}")
            continue

        if event.startswith("-MASA_"):
            manejado = manejar_eventos_masa(event, values, window)
            if manejado:
                continue

        if event == '-TABS-':
            estado.tab_actual = values['-TABS-']
            # Si el usuario acaba de volver al tab PSO y hay una exportación nueva,
            # refrescar la lista y seleccionar el modelo recién exportado.

            if estado.tab_actual == 'masa-TAB-':
                # Quizás limpiar el estado visual si es necesario
                pass
            
            if estado.tab_actual == 'rna-TAB-' and getattr(estado, 'hay_dataset_nuevo', False):
                # Si entramos a RNA y hay un dataset nuevo de MASA, actualizamos la UI
                # (Necesitarías una función en rna_runner que actualice el combo de datasets)
                # rna_runner.actualizar_datasets_disponibles(window)
                estado.hay_dataset_nuevo = False # Consumir la bandera
                
            if estado.tab_actual == 'pso-TAB-' and estado.ultima_exportacion:
                pso_runner.refrescar_lista_modelos(window)
                try:
                    nuevo_nombre = Path(estado.ultima_exportacion).name
                    for modelo in estado.modelos_disponibles:
                        if modelo['nombre'] == nuevo_nombre:
                            window['pso-MODELO_COMBO-'].update(value=modelo['display'])
                            break
                except Exception:
                    pass
                estado.ultima_exportacion = None
            continue

        resultado = None
        if isinstance(event, str):
            if event.startswith('pso-') or event.startswith('res-'):
                resultado = pso_runner.handle(event, values, window)
            elif event.startswith('rna-'):
                resultado = rna_runner.handle(event, values, window)

        if resultado == 'REBUILD':
            window = _reconstruir(window)

        elif resultado == 'IR_A_RNA':
            # Reconstruir la ventana y cambiar al tab RNA
            window = _reconstruir(window)
            estado.tab_actual = 'rna-TAB-'
            try:
                window['-TABS-'].Widget.select(1)
            except Exception as exc:
                print(f"[ERROR] No se pudo cambiar de tab: {exc}")
            rna_runner.aplicar_presets(window)

    window.close()


if __name__ == '__main__':
    main()