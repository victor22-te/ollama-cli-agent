# Mi Primer Agente CLI 🤖

Un asistente de programación conversacional para la terminal, impulsado por IA local (usando [Ollama](https://ollama.com/)) y el framework Strands. 

Este agente es capaz de leer código, crear scripts y organizar carpetas en tu sistema de manera autónoma respondiendo a tus peticiones en lenguaje natural.

> **⚠️ Nota Importante:** 
> Este proyecto fue creado en tiempo libre, pensado específicamente para **uso sin internet**. Al ejecutarse de forma 100% local, el modelo no comparte tus datos con la nube, pero **su velocidad y rendimiento dependen por completo de la capacidad de tu máquina** (CPU/GPU y memoria RAM). Ten en cuenta que los tiempos de respuesta o la calidad de código generada variarán en función del modelo que tu computadora logre correr, por lo que tal vez no sea el enfoque más conveniente si buscas la velocidad de un servicio de paga.

> **⚠️ Nota Importante:** 
> Este proyecto fue creado en tiempo libre, pensado específicamente para **uso sin internet**. Al ejecutarse de forma 100% local, el modelo no comparte tus datos con la nube, pero **su velocidad y rendimiento dependen por completo de la capacidad de tu máquina** (CPU/GPU y memoria RAM). Ten en cuenta que los tiempos de respuesta o la calidad de código generada variarán en función del modelo que tu computadora logre correr, por lo que tal vez no sea el enfoque más conveniente si buscas la velocidad de un servicio de paga.

## 🚀 Características
- **Ejecución Local y Privada:** Utiliza el modelo `qwen2.5-coder:7b` (o el que tú elijas) corriendo localmente mediante Ollama.
- **Bucle Interactivo (REPL):** Mantiene una sesión continua de chat en la terminal.
- **Herramientas de Sistema:**
  - `read_file`: Lee y analiza el código de archivos existentes.
  - `write_python_file`: Crea o sobrescribe archivos en cualquier ruta.
  - `create_folder`: Crea directorios de forma inteligente.
- **Contexto Inteligente:** Entiende automáticamente cuál es tu directorio actual de trabajo y resuelve atajos como crear cosas directamente en tu "Escritorio".

## 🛠️ Instalación

El proyecto utiliza `uv` para la gestión del empaquetado. 

Para instalar el agente globalmente en tu sistema y poder llamarlo desde cualquier carpeta:

```bash
# Navega a la carpeta de este proyecto
cd Mi-Primer-Agente

# Instala el CLI de manera global
uv tool install . --force
```

## 💻 Uso

Simplemente abre cualquier terminal y ejecuta:

```bash
mi-agente "Crea una carpeta en el escritorio llamada 'demo' y adentro un script de Python que imprima hola mundo"
```

O inicia el modo interactivo tecleando únicamente:
```bash
mi-agente
```

---

## 🔧 Personalización (¡Hazlo tuyo!)

Este proyecto tiene una estructura modular pensada para que lo modifiques y extiendas. Aquí tienes algunas sugerencias de cómo adaptarlo a tus necesidades:

### 1. Cambia el Modelo de IA
En el archivo `mi_primer_agente/agent.py`, puedes cambiar el modelo por cualquier otro que tengas instalado en Ollama.
```python
# Ejemplo: si prefieres usar Llama 3 en lugar de Qwen
llm = OpenAIModel(model_id="llama3") 
```
*(No olvides hacer un `ollama pull llama3` en tu consola).*

### 2. Modifica la Personalidad (System Prompt)
En `mi_primer_agente/agent.py`, encontrarás la variable `system_prompt`. 
* **Sugerencia de cambio:** Modifica el texto para indicarle que siempre comente el código en inglés, que asuma que eres un desarrollador Senior y omita explicaciones obvias, o que se comporte como un experto exclusivamente en C++.

### 3. ¡Crea tus propias herramientas!
La verdadera magia del agente está en las herramientas que le das. Puedes darle nuevos superpoderes:
1. **Crea la lógica:** Añade un archivo en `mi_primer_agente/tools/` (por ejemplo, `terminal_tools.py`).
2. **Define la herramienta:** Crea una función decorada con `@tool` (ej. una que ejecute comandos `git` en la terminal, o busque cosas en Google). 
3. **Documéntala bien:** Asegúrate de escribir un buen `docstring` (las comillas triples debajo de la definición), ¡la IA lee eso para aprender cómo usar la herramienta!
4. **Regístrala:** Importa tu función en `mi_primer_agente/tools/__init__.py` y agrégala a la lista `ALL_TOOLS`.

¡Explora, rompe cosas y diviértete automatizando tu trabajo!
