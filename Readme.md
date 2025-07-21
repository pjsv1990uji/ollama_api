# 🧠 Flask + Ollama API

Este proyecto expone una API usando Flask que se conecta con un modelo local servido por [Ollama](https://ollama.com/). A continuación se detallan los pasos para instalar y ejecutar todo correctamente.

---

## ✅ Requisitos

- Python 3.10+
- `pip`
- [Ollama instalado](https://ollama.com/)
- Windows (estas instrucciones usan `set` para variables de entorno; para Linux/macOS ver nota abajo)

---

## 📦 Instalación de dependencias

```bash
pip install -r requirements.txt
pip install requests
```

## ⚙ Variables de entorno
Antes de ejecutar los servidores, asegúrate de definir las variables de entorno necesarias:
```bash
export FLASK_APP=ollama_api.py
export FLASK_ENV=development
export OLLAMA_HOST=0.0.0.0:11434
```

## Servidor Ollama
Ejeuctar ollama como servidor en un terminal.
```bash
ollama serve
```

## Verificación
Puedes probar que todo está funcionando enviando una solicitud POST al endpoint que hayas definido en ollama_api.py.