import pandas as pd
import os
import FreeSimpleGUI as sg
from MASA.masa_manager import MASAManager
from MASA.factory import obtener_surrogate
from estado import estado
from logica import rutas

def manejar_eventos_masa(event, values, window):
    """
    Maneja los eventos específicos de la pestaña MASA.
    """
    
    # 1. EVENTO: Cargar archivo
    if event == "-MASA_FILE_PATH-":
        filepath = values["-MASA_FILE_PATH-"]
        if not filepath:
            return True
            
        try:
            ext = os.path.splitext(filepath)[1].lower()
            if ext == '.csv':
                df = pd.read_csv(filepath)
            elif ext in ['.xls', '.xlsx']:
                df = pd.read_excel(filepath)
            else:
                raise ValueError("Formato no soportado.")

            # Actualizar texto de archivo
            nombre_archivo = os.path.basename(filepath)
            window["-MASA_FILE_INFO-"].update(f"{nombre_archivo} · {len(df)} filas · {len(df.columns)} columnas")
            
            # Actualizar tarjetas de estadísticas
            window["-MASA_STAT_ROWS-"].update(f"{len(df)} filas")
            window["-MASA_STAT_COLS-"].update(str(len(df.columns)))
            nulos = df.isnull().sum().sum()
            window["-MASA_STAT_QUALITY-"].update(f"{nulos} nulos")
            
            prev = df.head(5).astype(object)
            filas = []
            for fila in prev.itertuples(index=False, name=None):
                celdas = ['' if pd.isna(c) else str(c) for c in fila][:10]
                filas.append(celdas + [''] * (10 - len(celdas)))
            window["-MASA_TABLE-"].update(values=filas)
            headers_text = "  |  ".join([f"{col}" for col in df.columns])
            window["-MASA_HEADERS-"].update(headers_text)
            
            # Actualizar selectores
            columnas = list(df.columns)
            window["-MASA_TARGET_COL-"].update(values=columnas)
            window["-MASA_FEATURE_COLS-"].update(values=columnas)
            
            # --- LÓGICA DEL UMBRAL DE 100 FILAS ---
            num_filas = len(df)
            if num_filas < 100:
                window["-MASA_ALERT_COL-"].update(visible=True)
                window["-MASA_ALERT_TITLE-"].update("⚠️ Dataset pequeño detectado")
                window["-MASA_ALERT_MSG-"].update(f"El archivo tiene {num_filas} filas. Se recomienda enfáticamente activar MASA.")
                window["-MASA_STATUS-"].update("Dataset pequeño. Activa MASA para continuar.", text_color="#E08A1E")
            else:
                window["-MASA_ALERT_COL-"].update(visible=True)
                window["-MASA_ALERT_TITLE-"].update("✅ Dataset Suficiente")
                window["-MASA_ALERT_MSG-"].update(f"El archivo tiene {num_filas} filas. Puedes usar MASA si lo deseas.")
                window["-MASA_STATUS-"].update("Archivo cargado correctamente.", text_color="#2E9E6B")

        except Exception as e:
            window["-MASA_STATUS-"].update(f"Error al cargar: {str(e)}", text_color="#FF6B6B")
            sg.popup_error(f"No se pudo leer el archivo:\n{str(e)}")
        
        return True

    # 2. EVENTO: Toggle de Surrogante
    elif event == "-MASA_TOGGLE-":
        activado = values["-MASA_TOGGLE-"]
        window["-MASA_CONFIG_COL-"].update(visible=activado)
        window["-MASA_RUN-"].update(disabled=not activado)
        return True

    # 3. EVENTO: Ir a RNA (Bloqueo Suave)
    elif event == "-MASA_GO_RNA-":
        filepath = values["-MASA_FILE_PATH-"]
        if not filepath:
            sg.popup_error("Carga un archivo primero.")
            return True
            
        try:
            df = pd.read_csv(filepath) if filepath.endswith('.csv') else pd.read_excel(filepath)
            if len(df) < 100 and not getattr(estado, 'hay_dataset_nuevo', False):
                respuesta = sg.popup_yes_no(
                    f"El dataset tiene {len(df)} filas (menos de 100).\n\n"
                    "No has generado datos sintéticos con MASA.\n"
                    "¿Estás seguro de que deseas ir al constructor de RNA con tan pocos datos?\n\n"
                    "(Esto podría causar sobreajuste).",
                    title="Advertencia Metodológica"
                )
                if respuesta != "Yes":
                    return True 
            
            window['-TABS-'].Widget.select(1)
            estado.tab_actual = 'rna-TAB-'
            
        except Exception as e:
            sg.popup_error(f"Error al verificar el archivo: {e}")
        return True

    # 4. EVENTO: Ejecutar MASA
    elif event == "-MASA_RUN-":
        filepath = values.get("-MASA_FILE_PATH-", "")
        target_col = values.get("-MASA_TARGET_COL-", "")
        feature_cols = values.get("-MASA_FEATURE_COLS-", [])
        n_samples_str = values.get("-MASA_N_SAMPLES-", "0")
        tipo_modelo = values.get("-MASA_MODEL_TYPE-", "Gaussiano (GPR)")

        # --- Validaciones ---
        if not filepath or not target_col or not feature_cols:
            sg.popup_error("Asegúrate de cargar un archivo y seleccionar las variables X e Y.")
            return True
        if target_col in feature_cols:
            sg.popup_error("La Variable Objetivo no puede estar en las Entradas.")
            return True
        try:
            n_samples = int(n_samples_str)
            if n_samples <= 0: raise ValueError()
        except ValueError:
            sg.popup_error("La cantidad de datos debe ser un entero positivo.")
            return True

        # --- Ventana de guardado ---
        nombre_sugerido = f"Dataset_Aumentado_{target_col}"
        try:
            carpeta_base = rutas.carpeta_datos()
        except Exception:
            carpeta_base = os.getcwd()

        ruta_salida = sg.popup_get_file(
            'Guardar Dataset Sintético como...',
            save_as=True,
            default_extension='.csv',
            default_path=os.path.join(carpeta_base, nombre_sugerido),
            file_types=(("Archivos CSV", "*.csv"), ("Archivos Excel", "*.xlsx")),
            title="Exportar MASA",
            no_window=True
        )

        if not ruta_salida:
            window["-MASA_STATUS-"].update("Exportación cancelada.", text_color="gray")
            return True

        ext_salida = os.path.splitext(ruta_salida)[1].lower()
        if ext_salida not in ['.csv', '.xlsx']:
            ruta_salida += '.csv'

        # --- Ejecución ---
        window["-MASA_STATUS-"].update(f"⏳ Ejecutando MASA con {tipo_modelo}...", text_color="#E08A1E")
        window.refresh()

        try:
            modelo_auxiliar = obtener_surrogate(tipo_modelo)
            manager = MASAManager(surrogate_model=modelo_auxiliar)

            resultado = manager.run_augmentation_pipeline(
                filepath=filepath,
                feature_cols=feature_cols,
                target_col=target_col,
                n_samples=n_samples,
                output_path=ruta_salida
            )

            msj = f"✅ Éxito. Se generaron {resultado['n_synthetic_samples']} datos.\nGuardado en: {ruta_salida}"
            window["-MASA_STATUS-"].update(msj, text_color="#2E9E6B")
            
            estado.ruta_dataset_sintetico = ruta_salida
            estado.hay_dataset_nuevo = True
            
            sg.popup("MASA finalizado", f"El dataset sintético está listo en:\n{ruta_salida}")

        except Exception as e:
            window["-MASA_STATUS-"].update(f"❌ Error: {str(e)}", text_color="#FF6B6B")
            sg.popup_error(f"Ocurrió un error:\n{str(e)}")

        return True

    # 5. EVENTO: Limpiar
    elif event == "-MASA_CLEAR-":
        window["-MASA_FILE_PATH-"].update("")
        window["-MASA_FILE_INFO-"].update("Selecciona un archivo CSV o Excel")
        window["-MASA_STAT_ROWS-"].update("- filas")
        window["-MASA_STAT_COLS-"].update("-")
        window["-MASA_STAT_QUALITY-"].update("- nulos")
        window["-MASA_TABLE-"].update(values=[])
        window["-MASA_HEADERS-"].update("")
        window["-MASA_TARGET_COL-"].update(values=[], value="")
        window["-MASA_FEATURE_COLS-"].update(values=[], set_to_index=[])
        window["-MASA_ALERT_COL-"].update(visible=False)
        window["-MASA_TOGGLE-"].update(value=False)
        window["-MASA_CONFIG_COL-"].update(visible=False)
        window["-MASA_RUN-"].update(disabled=True)
        window["-MASA_STATUS-"].update("Estado: Esperando acción...", text_color="#6FB6FF")
        return True

    return False