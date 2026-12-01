# ui/ui_rna.py
import FreeSimpleGUI as sg


def layout_rna():
    control = [
        [sg.Text('Numero de muestras de entrenamiento'),
         sg.Input(key='rna-MUESTRAS-', size=(10, 1))],
        [sg.Text('Numero de capas ocultas'),
         sg.Input(key='rna-CAPAS-', size=(10, 1))],
        [sg.Text('Numero de neuronas por capa (separadas por comas)'),
         sg.Input(key='rna-NEURONAS-', size=(30, 1))],
        [sg.Text('Funcion de activacion (relu, sigmoid, tanh)'),
         sg.Input(key='rna-ACTIVACION-', size=(10, 1))],
        [sg.Text('Numero de epocas'),
         sg.Input(key='rna-EPOCAS-', size=(10, 1))],
        [sg.Text('Tamaño del batch'),
         sg.Input(key='rna-BATCH-', size=(10, 1))],
    ]
    frame1 = sg.Frame('Controles de la RNA', control, font='Any 12', expand_x=True)

    grafica = [[sg.Canvas(key='rna-CANVAS-', size=(500, 350),
                          expand_x=True, expand_y=True)]]
    frame2 = sg.Frame('Grafica de la RNA', grafica, font='Any 12', expand_x=True)

    validación = [
        [sg.Text('Predicciones del modelo', font='Any 12', expand_x=True)],
        [sg.Text('Ingrese los valores de las variables (separados por comas)'),
         sg.Input(key='rna-VALORES-', size=(30, 1))],
        [sg.Button('Predecir', key='rna-PREDICIR-', size=(15, 1))],
    ]
    frame3 = sg.Frame('Validación de entradas', validación,
                      font='Any 12', expand_x=True)

    funcion = [
        [sg.Text('Funcion matematica (ejemplo: x1**2 + x2**2)'),
         sg.Input(key='rna-FUNCION-', size=(30, 1))],
        [sg.Text('Numero de variables'),
         sg.Input(key='rna-NV-', size=(10, 1))],
        [sg.Text('Limite inferior por variable (separados por comas)'),
         sg.Input(key='rna-LIM_INF-', size=(30, 1))],
        [sg.Text('Limite superior por variable (separados por comas)'),
         sg.Input(key='rna-LIM_SUP-', size=(30, 1))],
    ]
    
    # --- Contenido de Datos Importados ---
    importacion = [
        [
            sg.Column([
                [sg.Text('Variable Objetivo (Y):')],
                [sg.Combo(values=[], key='rna-COL_Y-', size=(20, 1), readonly=True, enable_events=True)]
            ], pad=(0, 10)),
            
            sg.Column([
                [sg.Text('Variables de Entrada (X): (Ctrl+Clic)')],
                [sg.Listbox(values=[], select_mode=sg.LISTBOX_SELECT_MODE_MULTIPLE, key='rna-COL_X-', size=(25, 4))]
            ], pad=(0, 10))
        ],
        [sg.Button('Importar Datos', key='rna-IMPORTAR-', size=(15, 1))],
    ]

    # --- Frame Unificado de Origen de Datos ---
    origen_layout = [
        [sg.Text('Seleccione el origen de los datos:', font=('Helvetica', 10, 'bold'))],
        [
            sg.Radio('Generar Sintéticos', 'MODO-DATOS-RNA', key='rna-MODO-SINTETICO-', default=True, enable_events=True),
            sg.Radio('Importar Archivo', 'MODO-DATOS-RNA', key='rna-MODO-IMPORTADO-', enable_events=True),
        ],
        [sg.HorizontalSeparator(pad=(0, 10))],
        # sg.pin permite ocultar/mostrar estos bloques sin romper el layout
        [sg.pin(sg.Column(funcion, key='rna-FRAME-0-', visible=True))],
        [sg.pin(sg.Column(importacion, key='rna-FRAME-4-', visible=False))]
    ]
    
    frame_origen = sg.Frame('Origen de datos', origen_layout, font='Any 12', expand_x=True)

    columna1 = [
        [frame_origen],
        [sg.HorizontalSeparator()],
        [frame1],
        [sg.Button('Generar RNA', key='rna-GENERAR-', size=(15, 1))],
    ]

    return [
        [sg.Column(columna1, vertical_alignment='top'),
         sg.VerticalSeparator(), frame2],
        [sg.HorizontalSeparator()],
        [sg.Text('Progreso del entrenamiento:'),
         sg.ProgressBar(1, orientation='h', size=(40, 20),
                        key='rna-PROGRESO-', expand_x=True),
         sg.Text('0%', key='rna-PORCENTAJE-', size=(6, 1))],
        [sg.Text('Esperando parámetros...', key='rna-ESTADO-', expand_x=True)],
        [sg.HorizontalSeparator()],
        [frame3],
        [sg.HorizontalSeparator()],
        [
            sg.Button('Salir', key='rna-SALIR-', button_color=("white", "#8B0000"), size=(10, 1)),
            sg.Push(),
            sg.Button('Exportar Modelo', key='rna-EXPORTAR-', size=(15, 1)),
            sg.Button('Ir a PSO ➔', key='-RNA_GO_PSO-', button_color=("white", "#1E90FF"), size=(15, 1))
        ],
    ]