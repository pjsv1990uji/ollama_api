# Flask + Ollama API

Este proyecto expone una API usando Flask que se conecta con un modelo local servido por [Ollama](https://ollama.com/). A continuación se detallan los pasos para instalar y ejecutar todo correctamente.

---

## ✅ Requisitos

- Python 3.10+
- `pip`
- [Ollama instalado](https://ollama.com/)
- Windows (las instrucciones usan `set` para variables de entorno; para Linux/macOS ver nota abajo)

## 📦 Instalación de dependencias

```bash
pip install -r requirements.txt
```


## ⚙ Variables de entorno
Antes de ejecutar los servidores, asegúrate de definir las variables de entorno necesarias:
```bash
export FLASK_APP=ollama_api.py
export FLASK_ENV=development
export OLLAMA_HOST=0.0.0.0:11434
```

## Uso de archivos gguf
* Descomprimir los archivos que se encuentran en las carpetas Ollama0.5Chat y Ollama7BChat
* Abrir un terminal ubicado en las respectivas carpetas donde se encuentran los `.gguf` para registrar los modelos. Ejecutar lo siguiente
```bash
ollama create CUSTOM_MODEL_NAME -f Modelfile
```
* Comprobar que el modelo se haya registrado mediante el comando:
```bash
ollama list
```

## Configuración Ollama
1. Instalar el modelo Qwen2.5-7B. Si desea ejecutarlo para probar el modelo utilice el comando `run`. 
```bash
ollama pull qwen2.5
ollama run qwen2.5
```

2. Ejecutar ollama como servidor en un terminal.
```bash
ollama serve
```

## Configuracion APP Flask
En el archivo `ollama_api.py` colocar el mismo nombre con el que se definieron los modelos entrenados en las siguientes variables:
```bash
QWEN_MODEL_05_CHAT = ''
QWEN_MODEL_7B_CHAT = ''
```

## Verificación
Puedes probar que todo está funcionando enviando una solicitud POST a los endpoint que esta definido en ollama_api.py, o puede ejecutar cualquiera de los archivos Python con el nombre de: `ollama_chat_qwenYY.py`.
