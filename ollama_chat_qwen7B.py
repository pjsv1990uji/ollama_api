import ast
import ollama
from ollama_api import QWEN_MODEL_7B_CHAT

instruction_prompt = """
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
context = """Resumen Encargo
    Peritación de Reclamación de daños (Particulares) Modalidad
    05/12/2019 Fecha efecto póliza
    1421524725 Número póliza
    Ramo de la póliza 486451 - COMERCIO XXI 2024 - HOST (Comercios)
    681293475 Telf. Gestionador
    Usuario Inventado Gestionador
    Número de siniestro 123456789
    Protección jurídica Tipo de siniestro
    19/05/2021 16:52 Fecha y hora del encargo
    Compañía Aseguradora Test
     ALTALA TEST S.L Tomador
    Provincia ALICANTE
    Localidad Inventada
    SANT PEDRO 156 - 186165 Inevntada Domicilio
    Bar Descripción del Riesgo Asegurado
    Riesgo asegurado
    Datos Generales
    09/08/2019 11:00 Fecha y hora del siniestro
    Aparecen humedades en la pared de la cocina y en otra pared y se daña la madera 
    también.La semana pasada estuvieron quitando agua del hueco del ascensor  de la 
    comunidad
    Circunstancias del siniestro
    Indicaciones aclaratorias INTERVIENE EL REPARADOR REPARAHOGAR MARINA BAIXA, S.L. JUNTO CON 
    USTED EN ESTE SINIESTRO. PONGASE INMEDIATAMENTE EN CONTACTO 
    CON EL PARA LA VALORACION Y POSTERI
    Parte del siniestro
    Indicaciones de Salvador Asegurado: - Observaciones del tramitador
    Teléfono 1 692394227 (DE 00:00 A 00:00)
    DESCONOCIDO ALTALA TEST S.L Persona contacto
    Persona contacto y teléfono(s)
"""

prompt = "A continuación, se encuentra el texto obtenido del PDF a analizar.\n\n{}".format(context)

response = ollama.chat(
    model=QWEN_MODEL_7B_CHAT,
    # messages=[
    #     {"role": "user", "content": prompt}
    # ]
    messages=[
        {"role": "system", "content": instruction_prompt},
        {"role": "user", "content": prompt},
    ]
)

print(" ************ ANSWER ***********")
try:
    parsed = ast.literal_eval(response['message']['content'])
    print("✅ Diccionario cargado correctamente:")
    for key, value in parsed.items():
        print("{key}: {value}".format(key, value))
except Exception as e:
    print("Error al parsear JSON:", e)
