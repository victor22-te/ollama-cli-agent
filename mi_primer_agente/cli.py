"""Punto de entrada CLI — bucle interactivo (REPL)."""

import argparse
import json
import re

from .agent import create_agent
from .tools import TOOL_NAMES
from .tools.file_tools import write_python_file, read_file
from .tools.folder_tools import create_folder


def _execute_tool(tool_name: str, args_dict: dict, agent) -> None:
    """Ejecuta una herramienta por nombre y muestra el resultado."""

    if tool_name == "write_python_file":
        file_path = args_dict.get("file_path", "")
        code = args_dict.get("code", "")
        print(f"\n🛠️  [Herramienta] Llamando a: write_python_file('{file_path}', ...)")
        resultado = write_python_file(file_path, code)
        print(f"\n✅ Resultado:\n{resultado}")

    elif tool_name == "create_folder":
        folder_path = args_dict.get("folder_path", args_dict.get("folder_name", ""))
        print(f"\n🛠️  [Herramienta] Llamando a: create_folder('{folder_path}')")
        resultado = create_folder(folder_path)
        print(f"\n✅ Resultado:\n{resultado}")

    elif tool_name == "read_file":
        file_path = args_dict.get("file_path", "")
        print(f"\n🛠️  [Herramienta] Llamando a: read_file('{file_path}')")
        resultado = read_file(file_path)

        if "Error" in resultado:
            print(f"\n❌ Error al leer: {resultado}")
        else:
            print(f"\n✅ Archivo leído exitosamente ({len(resultado)} caracteres).")
            print("Agente: Analizando el archivo...\n")
            # Realimentar al agente con el contenido del archivo
            feedback_prompt = (
                f"He usado read_file en '{file_path}'. "
                f"Aquí está el contenido del archivo:\n```\n{resultado}\n```\n"
                f"Por favor, responde a la solicitud original del usuario basándote en este código."
            )
            second_response = agent(feedback_prompt)
            print(str(second_response))


def _parse_and_run_tools(response_str: str, agent) -> None:
    """Analiza la respuesta del modelo buscando llamadas a herramientas y las ejecuta."""

    # Construir patrón dinámico a partir de los nombres registrados
    names_pattern = "|".join(TOOL_NAMES)
    pattern = re.compile(rf'\{{\s*"name"\s*:\s*"({names_pattern})"')
    found_any = False

    for match in pattern.finditer(response_str):
        if not found_any:
            # Imprime el texto previo a la primera herramienta
            text_part = response_str[: match.start()].strip()
            if text_part:
                print(text_part)
            found_any = True

        start_idx = match.start()
        try:
            tool_data, _ = json.JSONDecoder().raw_decode(response_str[start_idx:])
            tool_name = tool_data.get("name")
            args_dict = tool_data.get("arguments", {})
            _execute_tool(tool_name, args_dict, agent)
        except Exception as e_json:
            print(f"\n[INFO] Error decodificando el JSON de la herramienta: {e_json}")

    if not found_any:
        # Si no hay ninguna herramienta, imprimir la respuesta normal
        print(response_str)


def main():
    """Punto de entrada principal del CLI."""

    parser = argparse.ArgumentParser(description="Mi Primer Agente CLI")
    parser.add_argument(
        "prompt",
        type=str,
        nargs="?",
        help="El prompt para el agente",
        default="Hola, preséntate brevemente y dime qué puedes hacer.",
    )
    args = parser.parse_args()

    print("Iniciando agente con el modelo qwen2.5-coder:7b...\n")
    agent = create_agent()

    # Determinar el prompt inicial
    prompt_actual = args.prompt
    if prompt_actual == "Hola, preséntate brevemente y dime qué puedes hacer.":
        prompt_actual = None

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
            _parse_and_run_tools(response_str, agent)
        except Exception as e:
            print(f"\nError al ejecutar el agente: {e}")

        print("-" * 40)
        prompt_actual = None
