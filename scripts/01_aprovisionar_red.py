import os
from dotenv import load_dotenv
from netmiko import ConnectHandler

load_dotenv()
SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")

routers = [
    {"hostname": "RTR-CORE-HUARAZ", "ip": "192.168.1.1", "octeto": "1", "sede": "Huaraz Core"},
    {"hostname": "RTR-SUC-CARAZ", "ip": "192.168.1.2", "octeto": "2", "sede": "Caraz"},
    {"hostname": "RTR-SUC-CARHUAZ", "ip": "192.168.1.3", "octeto": "3", "sede": "Carhuaz"},
    {"hostname": "RTR-SUC-YUNGAY", "ip": "192.168.1.4", "octeto": "4", "sede": "Yungay"},
    {"hostname": "RTR-SUC-CHIMBOTE", "ip": "192.168.1.5", "octeto": "5", "sede": "Chimbote"},
]

for r in routers:
    print(f"[*] Conectando a {r['hostname']} ({r['ip']})...")
    dispositivo = {
        "device_type": "cisco_ios",
        "host": r["ip"],
        "username": SSH_USER,
        "password": SSH_PASS,
    }
    o = r["octeto"]
    comandos = [
        "interface Loopback10",
        f"description Gestion NOC - Sede {r['sede']}",
        f"ip address 10.{o}.10.1 255.255.255.255",
        "no shutdown",
        "interface Loopback20",
        f"description Red Clientes - Sede {r['sede']}",
        f"ip address 10.{o}.20.1 255.255.255.255",
        "no shutdown",
        "interface Loopback30",
        f"description Servicios Internos - Sede {r['sede']}",
        f"ip address 10.{o}.30.1 255.255.255.255",
        "no shutdown",
        "router ospf 1",
        "network 192.168.1.0 0.0.0.255 area 0",
        f"network 10.{o}.10.1 0.0.0.0 area 0",
        f"network 10.{o}.20.1 0.0.0.0 area 0",
        f"network 10.{o}.30.1 0.0.0.0 area 0",
    ]
    conn = ConnectHandler(**dispositivo)
    conn.send_config_set(comandos)
    conn.save_config()
    conn.disconnect()
    print(f"[+] {r['hostname']} aprovisionado correctamente.")
