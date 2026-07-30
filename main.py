import argparse
import os
import json
import re
from strands import Agent, tool
from strands.models.openai import OpenAIModel

@tool
def create_python_project(folder_name: str, file_name: str, code: str) -> str:
    """
    Crea una carpeta y un archivo de script dentro de ella con el código proporcionado.
    Útil para crear proyectos o scripts de Python.
    """
    try:
        os.makedirs(folder_name, exist_ok=True)
        file_path = os.path.join(folder_name, file_name)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)
        return f"¡Éxito! Carpeta '{folder_name}' y archivo '{file_name}' creados."
    except Exception as e:
        return f"Error de ejecución: {str(e)}"

def main():
    parser = argparse.ArgumentParser(description="Mi Primer Agente CLI")
    parser.add_argument(
        "prompt", 
        type=str, 
        nargs="?", 
        help="El prompt para el agente", 
        default="Hola, preséntate brevemente y dime qué puedes hacer."
    )
    args = parser.parse_args()

    print("Iniciando agente con el modelo qwen2.5-coder:7b...\n")
    
    # 1. Configurar el modelo local de Ollama usando la compatibilidad OpenAI
    os.environ["OPENAI_API_KEY"] = "ollama"
    os.environ["OPENAI_BASE_URL"] = "http://127.0.0.1:11434/v1"
    
    llm = OpenAIModel(model_id="qwen2.5-coder:7b")

    # 2. Crear el agente con nuestra nueva herramienta segura
    agent = Agent(
        model=llm,
        tools=[create_python_project]
    )

    # 3. Ejecutar el agente
    print(f"Usuario: {args.prompt}")
    print("Agente: Pensando...\n")
    
    try:
        # Algunos modelos locales envuelven el tool_call en texto Markdown que Strands no procesa,
        # o fallan al escapar strings de bash. Usar una función de Python lo soluciona.
        response = agent(args.prompt)
        print(response)
            
    except Exception as e:
        print(f"\nError al ejecutar el agente: {e}")
        # Ayuda si el SDK de strands falla por JSON mal formado
        error_msg = str(e)
        if "escape" in error_msg.lower() or "json" in error_msg.lower():
            print("\n[INFO] El modelo generó un JSON mal formado que el SDK no pudo leer.")
            print("Intenta reformular el prompt para que sea más simple.")

if __name__ == "__main__":
    main()
