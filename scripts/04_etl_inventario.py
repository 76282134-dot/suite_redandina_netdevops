import json
import xml.etree.ElementTree as ET

tree = ET.parse("datos/inventario_regional.xml")
root = tree.getroot()

inventario = []

for r in root.findall("router"):
    hostname = r.find("hostname").text
    loopbacks = int(r.find("total_loopbacks").text)

    if loopbacks != 3:
        raise ValueError(f"Error de validacion: {hostname} no tiene 3 loopbacks.")

    inventario.append({
        "hostname": hostname,
        "ip_gestion": r.find("ip_gestion").text,
        "sede": r.find("sede").text,
        "modelo": r.find("modelo").text,
        "total_loopbacks": loopbacks,
    })

with open("datos/inventario_regional.json", "w", encoding="utf-8") as f:
    json.dump({"red": "Red-Andina Telecom", "dispositivos": inventario}, f, indent=4)

print("[+] Archivo datos/inventario_regional.json generado y validado correctamente.")
