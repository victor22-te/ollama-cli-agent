import argparse
import os
import json
import re
from strands import Agent, tool
from strands.models.openai import OpenAIModel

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
    
    agent = Agent(
        model=llm,
        system_prompt=system_prompt,
        tools=[write_python_file, create_folder, read_file]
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
            
            # Buscar todas las posibles llamadas a herramientas
            pattern = re.compile(r'\{\s*"name"\s*:\s*"(write_python_file|create_folder|read_file)"')
            found_any = False
            
            for match in pattern.finditer(response_str):
                if not found_any:
                    # Imprime el texto previo a la primera herramienta
                    text_part = response_str[:match.start()].strip()
                    if text_part:
                        print(text_part)
                    found_any = True
                    
                start_idx = match.start()
                try:
                    # raw_decode extrae un objeto JSON válido desde el índice start_idx
                    # Esto evita problemas con llaves anidadas en el código C o Python
                    tool_data, _ = json.JSONDecoder().raw_decode(response_str[start_idx:])
                    tool_name_matched = tool_data.get("name")
                    args_dict = tool_data.get("arguments", {})
                    
                    if tool_name_matched == "write_python_file":
                        file_path = args_dict.get("file_path", "")
                        code = args_dict.get("code", "")
                        print(f"\n🛠️  [Herramienta] Llamando a: write_python_file('{file_path}', ...)")
                        resultado = write_python_file(file_path, code)
                        print(f"\n✅ Resultado:\n{resultado}")
                        
                    elif tool_name_matched == "create_folder":
                        folder_path = args_dict.get("folder_path", args_dict.get("folder_name", ""))
                        print(f"\n🛠️  [Herramienta] Llamando a: create_folder('{folder_path}')")
                        resultado = create_folder(folder_path)
                        print(f"\n✅ Resultado:\n{resultado}")

                    elif tool_name_matched == "read_file":
                        file_path = args_dict.get("file_path", "")
                        print(f"\n🛠️  [Herramienta] Llamando a: read_file('{file_path}')")
                        resultado = read_file(file_path)
                        
                        if "Error" in resultado:
                            print(f"\n❌ Error al leer: {resultado}")
                        else:
                            print(f"\n✅ Archivo leído exitosamente ({len(resultado)} caracteres).")
                            print("Agente: Analizando el archivo...\n")
                            # Realimentar al agente con el contenido del archivo para que genere sugerencias
                            feedback_prompt = f"He usado read_file en '{file_path}'. Aquí está el contenido del archivo:\n```\n{resultado}\n```\nPor favor, responde a la solicitud original del usuario basándote en este código."
                            second_response = agent(feedback_prompt)
                            print(str(second_response))
                        
                except Exception as e_json:
                    print(f"\n[INFO] Error decodificando el JSON de la herramienta: {e_json}")
                    
            if not found_any:
                # Si no hay ninguna herramienta, imprimir la respuesta normal
                print(response_str)
                
        except Exception as e:
            print(f"\nError al ejecutar el agente: {e}")
            
        print("-" * 40)
        prompt_actual = None

if __name__ == "__main__":
    main()
