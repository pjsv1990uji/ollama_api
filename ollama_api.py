from flask import Flask, request, jsonify
import requests
import json
import ollama

from Class.InformeClasificado import InformeClasificado

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:7b"
HEADERS = {
    "Content-Type": "application/json"
}

QWEN_MODEL_05_CHAT = 'peritajes-custom-05'
QWEN_MODEL_7B_CHAT = 'qwen7B-tuned'

INSTRUCTION = """
  Eres un experto en análisis de informes de peritajes, se te pide que analices el texto extraido del informe PDF y obtengas los campos detallados más adelante , aunque los títulos o nombres cambien, y los devuelvas en formato diccionario de python, sin repetir claves. 
  Usa sinónimos y contexto para identificarlos correctamente.
  Campos requeridos (nombre_clave => descripción y tag/pistas de como pueden ser encontrados):
  - nombre_asegurado => Asegurado. Puede aparecer como: "Tomador", "Asegurado", "Nombre del asegurado", "Cliente", "Nombre del afectado",etc.
  - phone_asegurado => Teléfono del asegurado. Puede aparecer como: "teléfono", "tel", "contacto", "Teléfono 1". Evitar valores en secciones del agente, gestionador, persona contacto,etc.
  - phone2_asegurado => Móvil adicional del asegurado. Busca cerca de "móvil", pero ignora si es igual al anterior.  Evitar valores en secciones del agente, gestionador,etc.
  - direccion_asegurado => Dirección o domicilio del asegurado. Puede aparecer como: "Domicilio", "Dirección", "Lugar de ocurrencia",etc.
  - postal_code => Código postal. Puede estar en la dirección del asegurado o como: "CP", "código postal".
  - localidad => Localidad del asegurado. Puede aparecer como:"Localidad" o al final de la dirección entre paréntesis, ej: (SAGUNTO).
  - contact_name => Nombre persona de contacto . Puede aparecer como:"Persona contacto", si no se encuentra es el mismo de nombre_asegurado.
  - contact_phone => Teléfono de la persona de contacto. Puede aparecer como:"Teléfono 1" cerca de la Persona de contacto, si no se encuentra es el mismo de phone_asegurado.
  - tramitador_name => Nombre del tramitador. Puede estar como: "Tramitador del siniestro", "Tramitador del expediente", "Gestionador".
  - tramitador_phone => Teléfono del tramitador. Puede estar como: "Telf. Gestionador", "Teléfono:" o "Telf:" despues del nombre del Gestionador/Tramitador.
  - tramitador_email => Email del tramitador. Puede estar como:"Correo del tramitador" o despues del nombre del gestionador/tramitador.
  - fecha_encargo => Fecha del encargo. Puede aparecer como:"Fecha y hora del encargo", "Fecha de asignación", o en sección "Peritación".
  - fecha_efecto => Fecha de efecto de la póliza. Puede aparecer como:"Fecha efecto póliza", "Fecha inicio poliza", "Inicio de vigencia", etc.
  - fecha_siniestro => Fecha de alta del siniestro. Puede aparecer como:"Fecha y hora del siniestro", "fecha del siniestro", "fecha del parte", "fecha de notificación del siniestro", o primera fecha en "Últimos siniestros".
  - tipo_siniestro => Tipo de siniestro. Puede aparecer como:"Tipo de siniestro", "Ramo". Ejemplos: "agua", "robo", "autos", "Protección jurídica".
  - empresa_aseguradora => Nombre de la compañía aseguradora. Puede aparecer como:"Compañía", "Aseguradora", "Cía. Aseguradora", "compañía de seguros",.
  - continente => Continente asegurado. Valor asegurado del continente (numérico). Busca cerca de "Continente".
  - contenido => Contenido asegurado. Valor asegurado del contenido (numérico). Busca cerca de "Contenido".
  - r_civil => Responsabilidad civil. Monto en responsabilidad civil (numérico).
  - expediente => Número de expediente . Prioriza: "NÚMERO DE SINIESTRO:", "Nº de siniestro", "Siniestro", luego "expediente", "número de caso", "número de informe".
  - poliza => Número de póliza. Puede aparecer como:"Póliza", "Nº de póliza", etc.
  - order_purpose => texto que explica el siniestro o encargo, se lo puede encontrar tras el texto de "CIRCUNSTANCIAS DEL SINIESTRO".
  - circumstances => Puede aparacer tras texto como: "Comentario", "Indicaciones aclaratorias", "Observaciones del tramitador". Si están ambas secciones, combínalas. No coloques el título de la sección. Si no hay texto debajo de una sección, ignórala. No repitas nada de order_purpose.
  Solo llena los campos anteriores, con el mismo nombre_clave y con texto plano, no crees subkeys o arrays dentro.
  Ponlos a None si no encuentras el respectivo value.
"""

# Analizar texto extraido de PDF de empresas para obtener los campos necesarios y crear un expediente / Modelo sin fine tuning
# Request al server local de Ollama
@app.route("/procesar-informe", methods=["POST"])
def procesar_informe():
    data = request.json
    texto = data.get("texto", "")
    prompt_usuario = data.get("prompt", "")

    if not texto or not prompt_usuario:
        return jsonify({"error": "Faltan texto o prompt"}), 400

    prompt_final = "{}\n\nTexto:\n{}".format(prompt_usuario, texto)
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt_final,
        "stream": False
    }
    try:
        response = requests.post(OLLAMA_URL,
                                 headers=HEADERS,
                                 data=json.dumps(payload))
        response.raise_for_status()
        resultado = response.json()["response"]
        return jsonify({"resultado": resultado})
    except Exception as e:
        print(str(e))
        return jsonify({"error": str(e)}), 500


# Analizar texto extraido de PDF de empresas para obtener los campos necesarios y crear un expediente / Modelo Qwen 2.5-0.5B con fine tuning
# Request al server local de Ollama
@app.route("/predict-ollama-05", methods=["POST"])
def predict_ollama_05():
    data = request.json
    texto = data.get("texto", "")
    prompt_usuario = data.get("prompt", "")

    if not texto or not prompt_usuario:
        return jsonify({"error": "Faltan texto o prompt"}), 400

    # Configuracion como texto plano, modelo entrenado con texto plano - no chat
    prompt_final = """A continuación, se muestra una instrucción que describe una tarea, acompañada de una entrada que proporciona más contexto. Escriba una respuesta que complete la solicitud adecuadamente.

        ### Instruction:
        {}

        ### Input:
        {}

        ### Response:""".format(prompt_usuario, texto)

    payload = {
        "model": QWEN_MODEL_05_CHAT,
        "prompt": prompt_final,
        "stream": False
    }

    try:
        print("Inicio")
        response = requests.post(OLLAMA_URL,
                                 headers=HEADERS,
                                 data=json.dumps(payload))
        response.raise_for_status()
        resultado = response.json()["response"]
        return jsonify({"resultado": resultado})
    except Exception as e:
        print(str(e))
        return jsonify({"error": str(e)}), 500


# Analizar texto extraido de PDF de empresas para obtener los campos necesarios y crear un expediente / Modelo Qwen 2.5-7B con fine tuning
# Request al server local de Ollama
@app.route("/predict-ollama-7b", methods=["POST"])
def predict_ollama_7B():
    data = request.json
    texto = data.get("texto", "")
    prompt_usuario = data.get("prompt", "")

    if not texto or not prompt_usuario:
        return jsonify({"error": "Faltan texto o prompt"}), 400

    # Prompt como chat
    prompt = f"""<|im_start|>system
        {prompt_usuario}
        <|im_end|>
        <|im_start|>user
        {texto}
        <|im_end|>
        <|im_start|>assistant
        """

    payload = {
        "model": QWEN_MODEL_7B_CHAT,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL,
                                 headers=HEADERS,
                                 data=json.dumps(payload))
        response.raise_for_status()
        resultado = response.json()["response"]
        return jsonify({"resultado": resultado})
    except Exception as e:
        print(str(e))
        return jsonify({"error": str(e)}), 500


# Analizar texto de reportes de los expedientes para generar texto en base a dichos valores/ Modelo Qwen 2.5-7B (base)
# Uso de la libreria ollama
@app.route('/inferir', methods=["POST"])
def predict_with_model():
    print("ENTRO")
    data = request.json
    texto = data.get("texto", "")
    instruction_prompt = data.get("prompt", "")

    if not texto or not instruction_prompt:
        return jsonify({"error": "Faltan texto o prompt"}), 400

    response = ollama.chat(
        model='qwen2.5:7b',
        messages=[
            {"role": "system", "content": instruction_prompt},
            {"role": "user", "content": texto},
        ],
        format=InformeClasificado.model_json_schema(),
        options={'temperature': 0.7}
    )
    data = InformeClasificado.model_validate_json(response.message.content)
    try:
        return jsonify({"resultado": data.dict()})
    except Exception as e:
        print(str(e))
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5005)
    # app.run()
