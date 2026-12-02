import FreeSimpleGUI as sg

def crear_layout_masa():
    header_font = ("Helvetica", 12, "bold")
    title_font = ("Helvetica", 16, "bold")
    
    # Paleta de colores para el Tema Oscuro
    CARD_BG = "#2b2b2b"      # Fondo de tarjetas
    ALERT_BG = "#3d2e1f"     # Fondo de alerta (marrón oscuro)
    TEXT_LIGHT = "#e0e0e0"   # Texto claro
    TEXT_MUTED = "#9aa0a6"   # Texto secundario
    ACCENT_ORANGE = "#E08A1E"
    ACCENT_GREEN = "#2E9E6B"

    # --- 1. ZONA SUPERIOR: Archivo y Alerta ---
    frame_archivo_layout = [
        [sg.Text("Archivo del experimento", font=title_font, text_color=TEXT_LIGHT)],
        [sg.Text("Selecciona un archivo CSV o Excel", key="-MASA_FILE_INFO-", text_color=TEXT_MUTED, size=(40, 1))],
        [sg.Input(key="-MASA_FILE_PATH-", enable_events=True, visible=False),
         sg.FileBrowse("Cargar Archivo", key="-MASA_BROWSE-", target="-MASA_FILE_PATH-", size=(15,1), button_color=("white", "#1F4E79"))]
    ]
    col_archivo = sg.Frame("", [[sg.Column(frame_archivo_layout, background_color=CARD_BG, pad=(20, 15))]], 
                           border_width=1, relief=sg.RELIEF_SOLID, expand_x=True, expand_y=True, background_color=CARD_BG)

    frame_alerta_layout = [
        [sg.Text("⚠️ Dataset pequeño detectado", key="-MASA_ALERT_TITLE-", font=header_font, text_color=ACCENT_ORANGE, background_color=ALERT_BG)],
        [sg.Text("Las filas están por debajo del umbral. Puedes activar MASA.", key="-MASA_ALERT_MSG-", size=(50, 2), text_color=TEXT_LIGHT, background_color=ALERT_BG)],
        [sg.Checkbox("Activar Modelo Surrogante (MASA)", key="-MASA_TOGGLE-", font=header_font, enable_events=True, default=False, text_color=TEXT_LIGHT, background_color=ALERT_BG)]
    ]
    col_alerta = sg.Frame("", [[sg.Column(frame_alerta_layout, background_color=ALERT_BG, pad=(20, 15))]], 
                          key="-MASA_ALERT_COL-", border_width=1, relief=sg.RELIEF_SOLID, expand_x=True, expand_y=True, visible=False, background_color=ALERT_BG)

    top_row = [[col_archivo, col_alerta]]

    # --- 2. TARJETAS DE ESTADÍSTICAS ---
    def make_card(title, key, color):
        return sg.Frame("", [
            [sg.Text(title, font=("Helvetica", 10), text_color=TEXT_MUTED, background_color=CARD_BG)],
            [sg.Text("-", key=key, font=("Helvetica", 20, "bold"), text_color=color, background_color=CARD_BG)]
        ], relief=sg.RELIEF_SOLID, border_width=1, background_color=CARD_BG, expand_x=True, pad=(10, 10))

    stats_layout = [[
        make_card("Tamaño del dataset", "-MASA_STAT_ROWS-", ACCENT_ORANGE),
        make_card("Columnas", "-MASA_STAT_COLS-", TEXT_LIGHT),
        make_card("Calidad", "-MASA_STAT_QUALITY-", ACCENT_GREEN)
    ]]

    # --- 3. CONFIGURACIÓN ---
    frame_config = [
        [sg.Text("Configuración de Variables y Modelo", font=header_font, text_color=TEXT_LIGHT, background_color=CARD_BG)],
        [
            sg.Column([
                [sg.Text("Variables de Entrada (X):", text_color=TEXT_LIGHT, background_color=CARD_BG)],
                [sg.Listbox(values=[], select_mode=sg.LISTBOX_SELECT_MODE_MULTIPLE, key="-MASA_FEATURE_COLS-", size=(30, 3))]
            ], pad=(0, 10), background_color=CARD_BG),
            sg.Column([
                [sg.Text("Variable Objetivo (Y):", text_color=TEXT_LIGHT, background_color=CARD_BG)],
                [sg.Combo([], key="-MASA_TARGET_COL-", size=(25, 1), readonly=True)],
            ], pad=(0, 10), background_color=CARD_BG),
            sg.Column([
                [sg.Text("Modelo Auxiliar:", text_color=TEXT_LIGHT, background_color=CARD_BG)],
                [sg.Combo(["Gaussiano (GPR)", "Polinomial (Lineal)"], default_value="Gaussiano (GPR)", key="-MASA_MODEL_TYPE-", readonly=True, size=(22, 1))],
            ], pad=(0, 10), background_color=CARD_BG),
            sg.Column([
                [sg.Text("Datos sintéticos:", text_color=TEXT_LIGHT, background_color=CARD_BG)],
                [sg.InputText(default_text="50000", key="-MASA_N_SAMPLES-", size=(10, 1))]
            ], pad=(0, 10), background_color=CARD_BG),
        ]
    ]
    col_config = sg.Frame("", [[sg.Column(frame_config, key="-MASA_CONFIG_COL-", background_color=CARD_BG, pad=(15, 15), visible=False)]], 
                          border_width=1, relief=sg.RELIEF_SOLID, expand_x=True, visible=True, background_color=CARD_BG)

    # --- 4. VISTA PREVIA ---
    frame_preview_layout = [
        [sg.Text("Vista previa de datos", font=header_font, text_color=TEXT_LIGHT, background_color=CARD_BG)],
        [sg.Text("", key="-MASA_HEADERS-", font=("Courier", 10, "bold"), expand_x=True, pad=(10, 0), text_color=TEXT_MUTED, background_color=CARD_BG)], 
        [sg.Table(values=[], headings=["1","2","3","4","5","6","7","8","9","10"], key="-MASA_TABLE-", 
                  max_col_width=25, auto_size_columns=True, display_row_numbers=False, num_rows=5, 
                  justification='center', alternating_row_color='#333333', expand_x=True)]
    ]
    frame_preview = sg.Frame("", frame_preview_layout, expand_x=True, background_color=CARD_BG, border_width=1)

    # --- 5. BARRA INFERIOR ---
    botones = [
        sg.Button("Salir", key="-MASA_SALIR-", button_color=("white", "#8B0000"), size=(10, 1)),
        sg.Button("Limpiar", key="-MASA_CLEAR-"),
        sg.Push(),
        sg.Text("Estado: Esperando acción...", key="-MASA_STATUS-", text_color="#6FB6FF", size=(50, 1), background_color=sg.theme_background_color()),
        sg.Push(),
        sg.Button("Ejecutar MASA", key="-MASA_RUN-", button_color=("white", "#2E8B57"), size=(15, 1), disabled=True),
        sg.Button("Ir a RNA ➔", key="-MASA_GO_RNA-", button_color=("white", "#1E90FF"), size=(15, 1))
    ]

    # --- LAYOUT PRINCIPAL ---
    layout = [
        [sg.Column(top_row, expand_x=True)], 
        [sg.Column(stats_layout, expand_x=True)], 
        [col_config], 
        [frame_preview], 
        [sg.VPush()], 
        [sg.HorizontalSeparator()],
        botones 
    ]
    
    return layout