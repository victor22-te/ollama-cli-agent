"""Herramientas para crear y gestionar carpetas."""

import os
from strands import tool


@tool
def create_folder(folder_path: str) -> str:
    """
    Crea una nueva carpeta en la ruta especificada.
    Si se trata de una ruta relativa, se crea en el directorio actual.
    Para rutas fuera del directorio actual, utiliza rutas absolutas.
    """
    try:
        folder_path = os.path.expanduser(folder_path)
        folder_path = os.path.abspath(folder_path)
        os.makedirs(folder_path, exist_ok=True)
        return f"¡Éxito! Carpeta '{folder_path}' creada."
    except Exception as e:
        return f"Error al crear carpeta: {str(e)}"
