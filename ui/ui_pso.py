# ui/ui_pso.py
import FreeSimpleGUI as sp


def layout_pso(nv, defaults=None, rna_info=None, mostrar_editar_config=False, modelo_actual='', mostrar_reentrenar=False, datos_info=None, mostrar_quitar_datos=False):
    if defaults is None:
        defaults = {}
    if rna_info is None:
        rna_info = 'No hay modelo RNA cargado. Se usará la función simbólica.'
    if datos_info is None:
        datos_info = ('No hay datos cargados. '
                      'Se usará la función simbólica o el modelo RNA.')

    metodos = ['Minimización', 'Maximización']
    lst = sp.Combo(
        metodos, font=('Arial', 16), enable_events=True,
        default_value=defaults.get('pso-OPT-', 'Minimización'),
        key='pso-OPT-',
    )

    # ------------------------------------------------------------------
    # SWITCH: Selección de origen (Datos o RNA)
    # ------------------------------------------------------------------
    switch_layout = [
        [sp.Text("Origen del objetivo:", font=("Arial", 12, "bold")),
         sp.Radio('Datos', 1, key='pso-SWITCH_DATOS-', enable_events=True,
                  default=True, font=("Arial", 11)),
         sp.Radio('RNA', 1, key='pso-SWITCH_RNA-', enable_events=True,
                  default=False, font=("Arial", 11)),
         sp.Radio('Simbólica', 1, key='pso-SWITCH_SIMB-', enable_events=True,
                  default=False, font=("Arial", 11))]
    ]
    frame_switch = sp.Frame('Origen del Objetivo', switch_layout,
                            font=("Arial", 12, "bold"), expand_x=True)

    # ------------------------------------------------------------------
    # Sección 0a: Carga de datos para Modo 1
    # ------------------------------------------------------------------
    seccion_datos = [
        [sp.Text('Cargue un CSV y defina un modelo paramétrico.',
                 font=("Arial", 10, "italic"), text_color='#B0B0B0', expand_x=True)],
        [sp.Button('Cargar datos (Modo 1)', key='pso-CARGAR_DATOS-', size=(22, 1)),
         sp.Column([[sp.Button('Quitar datos', key='pso-QUITAR_DATOS-', size=(18, 1))]],
                   key='pso-PIN_QUITAR_DATOS-', pad=(0, 0), visible=mostrar_quitar_datos)],
        [sp.Multiline(size=(60, 3), key='pso-INFO_DATOS-', disabled=True,
                      autoscroll=True, font=("Arial", 10), expand_x=True,
                      default_text=datos_info)],
    ]
    frame_datos = sp.pin(sp.Frame('Modo 1: Ajuste sobre datos', seccion_datos,
                           key='pso-FRAME-DATOS-', visible=True, 
                           font=("Arial", 12, "bold"), expand_x=True))

    # ------------------------------------------------------------------
    # Sección 0b: Importación de RNA
    # ------------------------------------------------------------------
    importacion = [
        [sp.Text('Cargue un modelo RNA previamente entrenado.',
                 font=("Arial", 10, "italic"), text_color='#B0B0B0', expand_x=True)],
        [sp.Text('Modelo RNA disponible:', font=("Arial", 12))],
        [sp.Combo(values=[], key='pso-MODELO_COMBO-', size=(45, 1), readonly=False,
                  font=("Arial", 11), default_value=''),
         sp.Button('⟳', key='pso-REFRESCAR_LISTA-', size=(4, 1)),
         sp.FolderBrowse('Examinar…', size=(12, 1), key='pso-EXAMINAR-', target='pso-RUTA_RNA-'),
         sp.Input(key='pso-RUTA_RNA-', size=(20, 1), visible=False)],
        [sp.Button('Cargar modelo RNA', key='pso-CARGAR_RNA-', size=(22, 1)),
         sp.Button('Quitar modelo',    key='pso-QUITAR_RNA-',  size=(18, 1))],
        [sp.Column([[sp.Button('Editar config PSO', key='pso-EDITAR_CONFIG-', size=(22, 1))]],
                   key='pso-PIN_EDITAR-', visible=mostrar_editar_config, pad=(0, 0)),
         sp.Column([[sp.Button('Reentrenar con estos datos', key='pso-REENTRENAR-', size=(22, 1))]],
                   key='pso-PIN_REENTRENAR-', visible=mostrar_reentrenar, pad=(0, 0))],
        [sp.Multiline(size=(60, 3), key='pso-INFO_RNA-', disabled=True,
                      autoscroll=True, font=("Arial", 10), expand_x=True, default_text=rna_info)],
    ]
    frame_rna = sp.pin(sp.Frame('Importación de RNA', importacion,
                         key='pso-FRAME-RNA-', visible=False, 
                         font=("Arial", 12, "bold"), expand_x=True))

    # ------------------------------------------------------------------
    # Sección 1: Controles (siempre visible)
    # ------------------------------------------------------------------
    controles = [
        [sp.Text("Nº Partículas", font=("Arial", 16), size=(13, 1)),
         sp.Input(key='pso-NP-', size=(10, 1), font=("Arial", 16),
                  default_text=defaults.get('pso-NP-', '10'))],
        [sp.Text("Nº Variables", font=("Arial", 16), size=(13, 1)),
         sp.Input(key='pso-NV-', size=(10, 1), font=("Arial", 16),
                  enable_events=True,
                  default_text=str(nv) if nv > 0 else ''),
         sp.Button('Actualizar', size=(10, 1), key='pso-ACTUALIZAR-')],
        [sp.Text("Nº Iteraciones", font=("Arial", 16), size=(13, 1)),
         sp.Input(key='pso-NI-', size=(10, 1), font=("Arial", 16),
                  default_text=defaults.get('pso-NI-', '10'))],
        [sp.Text("Función objetivo", font=("Arial", 16), size=(13, 1)),
         sp.Input(key='pso-FUNCION-', size=(25, 1), font=("Arial", 16),
                  default_text=defaults.get('pso-FUNCION-', '')),
         sp.Button('Ayuda', size=(10, 1), key='pso-AYUDA-')],
        [sp.Text("Optimización", font=("Arial", 16), size=(13, 1)), lst],
        [sp.Checkbox("Reducción de Inercia",
                     default=defaults.get('pso-D_W-', False),
                     key='pso-D_W-', size=(15)),
         sp.Checkbox("Parada temprana",
                     default=defaults.get('pso-P_T-', False),
                     key='pso-P_T-', size=(12)),
         sp.Checkbox("Gráfica de Historial",
                     default=defaults.get('pso-HIST-', False),
                     key='pso-HIST-', size=(15))],
    ]
    frame_1 = sp.Frame(
        'Controles', controles,
        key='pso-FRAME-1-', visible=True,
        font=("Arial", 12, "bold"),
        expand_x=True,
    )

    # ------------------------------------------------------------------
    # Botones de acción
    # ------------------------------------------------------------------
    botones_accion = [
        sp.Button('Iniciar PSO',         size=(12, 1), key='pso-INI-'),
        sp.Button('Importar Parámetros', size=(15, 1), key='pso-IMPORTAR-'),
        sp.Button('Controles Avanzados', size=(15, 1), key='pso-CONTROLES-'),
        sp.Button('Limpiar Datos',       size=(12, 1), key='pso-LIMPIAR-'),
    ]

    # ------------------------------------------------------------------
    # Panel de progreso (NUEVO)
    # ------------------------------------------------------------------
    progreso_layout = [
        [sp.Text('Estado:', size=(9, 1), font=("Arial", 11, "bold")),
         sp.Text('En espera...', key='pso-ESTADO-',
                 font=("Arial", 11), expand_x=True)],
        [sp.ProgressBar(1, orientation='h', size=(40, 18),
                        key='pso-PROGRESO-', expand_x=True,
                        bar_color=('#3B82F6', '#1F2937')),
         sp.Text('0%', key='pso-PORCENTAJE-', size=(6, 1),
                 font=("Arial", 11), justification='right')],
    ]
    frame_prog = sp.Frame(
        'Progreso del PSO', progreso_layout,
        font=("Arial", 12, "bold"),
        expand_x=True,
    )

        # ------------------------------------------------------------------
    # Sección 2: Límites de variables (columna derecha)
    # ------------------------------------------------------------------
    limites_layout = []
    if nv > 0:
        limites_layout.append([sp.Text("Límites de las variables", font=("Arial", 14, "bold"))])
        for i in range(nv):
            key_min = f'pso-MIN-{i}-'
            key_max = f'pso-MAX-{i}-'
            limites_layout.append([
                sp.Text(f"X_{i+1}", size=(6, 1), font=("Arial", 12)),
                sp.Text("Inf", size=(4, 1), font=("Arial", 12)),
                sp.Input(key=key_min, size=(8, 1), font=("Arial", 12), default_text=defaults.get(key_min, '')),
                sp.Text("Sup", size=(4, 1), font=("Arial", 12)),
                sp.Input(key=key_max, size=(8, 1), font=("Arial", 12), default_text=defaults.get(key_max, '')),
            ])
            
    # Quitamos size=(600, 500) y dejamos que expand_y haga el trabajo
    col_limites = sp.Column(limites_layout, scrollable=True, vertical_scroll_only=True,
                            key='pso-LIMITES-', visible=True, expand_y=True)
    
    # Quitamos size=(400, 500)
    frame_2 = sp.Frame('Límites de las variables', [[col_limites]],
                       font=("Arial", 12, "bold"), expand_x=True, expand_y=True)
    
    contenido_izq = [
        [frame_switch],
        [frame_datos],
        [frame_rna],
        [frame_1],
        [sp.Column([botones_accion], expand_x=True, pad=(0, 10))],
        [frame_prog],
    ]
    
    col_izq = sp.Column(
        contenido_izq, 
        vertical_alignment='top', 
        expand_x=True,
        expand_y=True
    )

    col_der = sp.Column([[frame_2]], vertical_alignment='top', expand_x=True, expand_y=True)

    botones_inferiores = [
        # Lado Izquierdo: Acciones de salida
        sp.Button('Cerrar', key='pso-CERRAR-', button_color=("white", "#8B0000"), size=(10, 1)),
        
        sp.Push(),
        
        # Lado Derecho: Acciones principales y avance
        sp.Button('Exportar Datos', size=(15, 1), key='pso-EXPORTAR-'),
        sp.Button('Ir a Resultados ➔', key='-PSO_GO_RES-', button_color=("white", "#1E90FF"), size=(18, 1)),
    ]

    return [
        [sp.HorizontalSeparator()],
        [col_izq, sp.VSeparator(), col_der],
        [sp.HSeparator()],
        [sp.Column([botones_inferiores], expand_x=True, pad=(0, 5))],
    ]