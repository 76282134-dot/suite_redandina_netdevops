import os
import time
from datetime import datetime
from dotenv import load_dotenv
from netmiko import ConnectHandler, NetmikoTimeoutException

load_dotenv()
SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")

routers = [
    {"hostname": "RTR-CORE-HUARAZ", "ip": "192.168.1.1"},
    {"hostname": "RTR-SUC-CARAZ", "ip": "192.168.1.2"},
    {"hostname": "RTR-SUC-CARHUAZ", "ip": "192.168.1.3"},
    {"hostname": "RTR-SUC-YUNGAY", "ip": "192.168.1.4"},
    {"hostname": "RTR-SUC-CHIMBOTE", "ip": "192.168.1.5"},
]

INTERFACES_CRITICAS = ["FastEthernet0/0", "Loopback10", "Loopback20", "Loopback30"]
os.makedirs("logs", exist_ok=True)

def registrar_log(mensaje):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"[{ts}] {mensaje}"
    print(linea)
    with open("logs/auditoria_noc.log", "a") as f:
        f.write(linea + "\n")

for ronda in range(1, 4):
    print(f"\n=== RONDA DE AUDITORIA {ronda}/3 ===")
    for r in routers:
        try:
            conn = ConnectHandler(
                device_type="cisco_ios",
                host=r["ip"],
                username=SSH_USER,
                password=SSH_PASS,
                conn_timeout=5,
            )
            salida_int = conn.send_command("show ip interface brief")

            for linea in salida_int.splitlines():
                for iface in INTERFACES_CRITICAS:
                    if linea.startswith(iface) and ("down" in linea.lower()):
                        registrar_log(
                            f"ALERTA INTERFAZ: {iface} caida en {r['hostname']}. Ejecutando autoreparacion..."
                        )
                        conn.send_config_set([f"interface {iface}", "no shutdown"])
                        registrar_log(f"REPARACION EXITOSA: {iface} levantada en {r['hostname']}.")

            if r["hostname"] == "RTR-CORE-HUARAZ":
                ospf_out = conn.send_command("show ip ospf neighbor")
                vecinos_full = [l for l in ospf_out.splitlines() if "FULL" in l]
                if len(vecinos_full) < 4:
                    registrar_log(
                        f"ALERTA CRITICA OSPF en {r['hostname']}: Se detectaron {len(vecinos_full)}/4 vecinos activos."
                    )

            conn.disconnect()

        except (NetmikoTimeoutException, Exception):
            registrar_log(f"FALLA DE CONEXION: Router {r['hostname']} ({r['ip']}) inalcanzable.")

    if ronda < 3:
        time.sleep(15)
