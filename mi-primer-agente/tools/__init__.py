"""Herramientas disponibles para el agente."""

from .file_tools import write_python_file, read_file
from .folder_tools import create_folder

# Lista centralizada de todas las herramientas
ALL_TOOLS = [write_python_file, create_folder, read_file]

# Nombres de herramientas para el parser de JSON
TOOL_NAMES = [t.__name__ for t in ALL_TOOLS]
