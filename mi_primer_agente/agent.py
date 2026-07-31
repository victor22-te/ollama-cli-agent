"""Configuración y creación del agente."""

import os
from strands import Agent
from strands.models.openai import OpenAIModel

from .tools import ALL_TOOLS


def create_agent() -> Agent:
    """Configura el modelo LLM y crea el agente con todas las herramientas."""
    
    # Configurar el modelo local de Ollama usando la compatibilidad OpenAI
    os.environ["OPENAI_API_KEY"] = "ollama"
    os.environ["OPENAI_BASE_URL"] = "http://127.0.0.1:11434/v1"

    llm = OpenAIModel(model_id="qwen2.5-coder:7b")

    # Construir el system prompt con contexto del entorno
    cwd = os.getcwd()
    home = os.path.expanduser("~")
    desktop = os.path.join(home, "Desktop")
    system_prompt = (
        f"Eres un asistente de programación. El directorio actual es: {cwd}. "
        f"Tu directorio 'home' es: {home}. "
        f"IMPORTANTE: Si el usuario pide crear algo en el 'escritorio' o 'desktop', "
        f"DEBES usar la ruta absoluta exacta: {desktop}\\<nombre>. "
        f"Si pide crear un archivo DENTRO de una carpeta en el escritorio, la ruta DEBE ser completa: {desktop}\\<carpeta>\\<archivo>. "
        f"Si no se especifica una ruta distinta, usa el directorio actual. "
        f"Usa las herramientas write_python_file, create_folder y read_file según se necesite."
    )

    return Agent(
        model=llm,
        system_prompt=system_prompt,
        tools=ALL_TOOLS,
    )
