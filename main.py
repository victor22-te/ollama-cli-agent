import argparse
import subprocess
from strands import Agent, tool
from strands.models.openai import OpenAIModel
from strands_tools import calculator

@tool
def custom_shell(command: str) -> str:
    """
    Ejecuta un comando de terminal (PowerShell o CMD) en Windows.
    Útil para crear carpetas, mover archivos o listar directorios.
    """
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout
        else:
            return f"Error ({result.returncode}): {result.stderr}"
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
    
    import os
    os.environ["OPENAI_API_KEY"] = "ollama"
    os.environ["OPENAI_BASE_URL"] = "http://127.0.0.1:11434/v1"

    # 1. Configurar el modelo local de Ollama usando la compatibilidad OpenAI (mejor soporte para tools)
    llm = OpenAIModel(model_id="qwen2.5-coder:7b")

    # 2. Crear el agente con herramientas
    agent = Agent(
        model=llm,
        tools=[calculator, custom_shell]
    )

    # 3. Ejecutar el agente
    print(f"Usuario: {args.prompt}")
    print("Agente: Pensando...\n")
    
    try:
        import re
        import json
        
        response = agent(args.prompt)
        response_str = str(response)
        
        # Limpiar salida si el modelo la repite o escupe JSON crudo
        if "{" in response_str:
            # Imprimir solo texto antes del JSON si lo hay
            text_part = response_str.split("{")[0].strip()
            if text_part:
                print(text_part)
                
            # Buscar el JSON de la herramienta
            match = re.search(r'\{\s*"name"\s*:\s*"custom_shell".*?\}', response_str, re.DOTALL)
            if match:
                tool_data = json.loads(match.group(0))
                cmd = tool_data["arguments"].get("command", "")
                print(f"\n🛠️  [El modelo intentó usar una herramienta]")
                print(f"Ejecutando comando: {cmd}")
                
                # Ejecutar la herramienta manualmente
                resultado = custom_shell(cmd)
                print(f"\n✅ Resultado del sistema:\n{resultado}")
            else:
                print(response_str)
        else:
            print(response_str)
            
    except Exception as e:
        print(f"\nError al ejecutar el agente: {e}")

if __name__ == "__main__":
    main()
