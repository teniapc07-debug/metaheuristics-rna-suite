# estado.py
class SalidaCompartida:
    """Buffer de texto único para el panel de salida (res-OUTPUT-).

    Lo comparten `OutputGUI` (stdout/stderr) y el `GUIHandler` del
    logging. Si cada uno mantuviera su propio buffer, cada `update()`
    reemplazaría todo el contenido del Multiline y se perderían
    mutuamente las líneas del otro.
    """
    def __init__(self):
        self.window = None
        self.key = None
        self.texto = ''

    def fijar_ventana(self, window, key):
        self.window = window
        self.key = key
        self._volcar()

    def escribir(self, mensaje):
        if not mensaje:
            return
        self.texto += mensaje
        self._volcar()

    def limpiar(self):
        self.texto = ''
        self._volcar()

    def _volcar(self):
        if self.window is None or self.key is None:
            return
        try:
            self.window[self.key].update(self.texto)
        except Exception:
            pass


salida = SalidaCompartida()


class OutputGUI:
    """Redirige stdout/stderr al panel de salida compartido."""
    def __init__(self, window, key, stream=None):
        self.window = window
        self.key = key
        self.stream = stream
        salida.fijar_ventana(window, key)

    def write(self, message):
        if not message:
            return
        if self.stream is not None:
            self.stream.write(message)
        salida.escribir(message.replace('\r\n', '\n'))

    def flush(self):
        if self.stream is not None:
            self.stream.flush()


class Estado:
    def __init__(self):
        # --- PSO ---
        self.nv = 0
        self.tab_actual = 'pso-TAB-'
        self.defaults = {
            'pso-MODO_BASICO-':    True,
            'pso-MODO_IMPORTADO-': False,
            'pso-OPT-':            'Minimización',
            'pso-NP-':             '',
            'pso-NI-':             '',
            'pso-FUNCION-':        '',
            'pso-D_W-':            True,
            'pso-HIST-':           False,
            'pso-P_T-':            False,
            'pso-W_I-':            '0.9',
            'pso-W_F-':            '0.4',
            'pso-C1-':             '1.5',
            'pso-C2-':             '1.5',
            'pso-RONDAS-':         '10',
            'pso-TOL-':            '1e-6',
        }
        self.datos_info_texto = 'No hay datos cargados. Se usará la función simbólica o el modelo RNA.'

        # --- Función objetivo activa (simbólica o RNA) ---
        self.funcion_objetivo_rna = None
        self.ruta_rna = None
        self.rna_info_texto = 'No hay modelo RNA cargado. Se usará la función simbólica.'

        # --- RNA ---
        self.rna_datos_importados: dict | None = None
        self.rna_modelo: object | None = None
        self.rna_escalador_x: object | None = None
        self.rna_escalador_y: object | None = None
        self.rna_nv: int | None = None
        self.rna_lim_inf_global: list | None = None
        self.rna_lim_sup_global: list | None = None
        self.rna_columnas_x_global: list | None = None

        # --- Resultados (figura persistente) ---
        self.ultima_figura = None
        self.ultima_figura_rna = None
        self.ultimo_dtframe = None
        self.historial_visible = False

         # --- Lista de modelos RNA disponibles ---
        self.modelos_disponibles = []
        self.ultima_exportacion = None
        self.modelo_combo_actual = ''

        # --- Punto 5: reentrenamiento desde PSO ---
        self.rna_presets: dict | None = None
        self.modelo_con_origen: dict | None = None

        # --- Modo 1_ PSO sobre datos ---
        self.funcion_objetivo_datos = None
        self.datos_X = None
        self.datos_y = None
        self.datos_metrica = 'mse'
        self.datos_modelo = None
        self.datos_expr = None
        self.datos_d = None
        self.datos_figura = None

        self.ultima_ecuacion_opt = "No hay ecuación generada. Ejecuta el PSO en Modo Datos."

estado = Estado()