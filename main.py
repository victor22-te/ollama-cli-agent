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

    # 3. Ejecutar el agente en bucle
    prompt_actual = args.prompt
    if prompt_actual == "Hola, preséntate brevemente y dime qué puedes hacer.":
        prompt_actual = None # No usar el default si el usuario quiere interactuar

    print("¡Agente listo! Escribe 'salir' o 'exit' para terminar.\n")

    while True:
        if prompt_actual is None:
            try:
                prompt_actual = input("Usuario: ")
            except (KeyboardInterrupt, EOFError):
                print("\n¡Hasta luego!")
                break
            
            if prompt_actual.strip().lower() in ["salir", "exit", "quit"]:
                print("¡Hasta luego!")
                break
            
            if not prompt_actual.strip():
                prompt_actual = None
                continue
        else:
            print(f"Usuario: {prompt_actual}")

        print("Agente: Pensando...\n")
        
        try:
            response = agent(prompt_actual)
            response_str = str(response)

            # Analizar si el modelo devolvió JSON crudo de la herramienta
            import json
            import re
            
            # Busca el bloque JSON (asegurándonos de agarrar la llave de cierre final)
            match = re.search(r'\{\s*"name"\s*:\s*"create_python_project".*?\}\s*\}', response_str, re.DOTALL)
            
            if match:
                # Imprime el texto previo si existe
                text_part = response_str.split("{")[0].strip()
                if text_part:
                    print(text_part)
                    
                try:
                    tool_data = json.loads(match.group(0))
                    args_dict = tool_data.get("arguments", {})
                    
                    # Extrae argumentos
                    folder = args_dict.get("folder_name", "")
                    file_n = args_dict.get("file_name", "")
                    code = args_dict.get("code", "")
                    
                    print(f"\n🛠️  [El modelo intentó usar una herramienta]")
                    print(f"Llamando a: create_python_project('{folder}', '{file_n}', ...)")
                    
                    # Ejecutar la herramienta manualmente
                    resultado = create_python_project(folder, file_n, code)
                    print(f"\n✅ Resultado del sistema:\n{resultado}")
                    
                except Exception as e_json:
                    print(f"\n[INFO] El JSON del modelo fue inválido: {e_json}")
                    print(response_str)
            else:
                # Si no hay herramienta, imprimir la respuesta normal
                print(response_str)
                
        except Exception as e:
            print(f"\nError al ejecutar el agente: {e}")
            
        print("-" * 40)
        prompt_actual = None

if __name__ == "__main__":
    main()
