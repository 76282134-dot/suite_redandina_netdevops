import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL")
API_TOKEN = os.getenv("API_TOKEN")

with open("datos/inventario_regional.json", "r", encoding="utf-8") as f:
    payload = json.load(f)

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

respuesta = requests.post(API_URL, json=payload, headers=headers)
print(f"[*] Codigo de estado HTTP: {respuesta.status_code}")
print(respuesta.json())
