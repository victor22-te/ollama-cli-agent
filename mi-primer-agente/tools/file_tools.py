"""Herramientas para leer y escribir archivos."""

import os
from strands import tool


@tool
def write_python_file(file_path: str, code: str) -> str:
    """
    Crea o sobrescribe un archivo en la ruta especificada con el código proporcionado.
    Si la ruta contiene carpetas que no existen, se crearán automáticamente.
    IMPORTANTE: Si el usuario solo pide un archivo sin carpeta, proporciona solo el nombre (ej. 'script.py') o una ruta absoluta.
    Para rutas fuera del directorio actual, utiliza rutas absolutas basándote en la información del sistema.
    """
    try:
        # Resolver ruta (expandir ~ si el LLM la usa y convertir a absoluta)
        file_path = os.path.expanduser(file_path)
        file_path = os.path.abspath(file_path)

        folder = os.path.dirname(file_path)
        if folder:
            os.makedirs(folder, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)
        return f"¡Éxito! Archivo guardado en '{file_path}'."
    except Exception as e:
        return f"Error de ejecución: {str(e)}"


@tool
def read_file(file_path: str) -> str:
    """
    Lee y devuelve el contenido de un archivo en la ruta especificada.
    Útil para inspeccionar código o archivos.
    """
    try:
        file_path = os.path.expanduser(file_path)
        file_path = os.path.abspath(file_path)
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error al leer el archivo: {str(e)}"
