import os
import subprocess
import time
from datetime import datetime


sites = [
    "google.com",
    "youtube.com",
    "github.com",
    "uol.com.br",
    "globo.com",
]

ARQUIVO_LOG = "log_disponibilidade.txt"
INTERVALO_VERIFICACAO = 600


def verificar_status(site):
    if os.name == "nt":
        comando = ["ping", "-n", "1", site]
    else:
        comando = ["ping", "-c", "1", site]

    resultado = subprocess.run(
        comando,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    return resultado.returncode == 0


def registrar_falha(site):
    horario = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    with open(ARQUIVO_LOG, "a", encoding="utf-8") as arquivo:
        arquivo.write(f"{horario} - Site fora do ar: {site}\n")


def notificar_administrador(site):
    horario = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    print(f"[ALERTA ADMIN] {horario} - Enviando notificacao de queda para o administrador: {site}")


while True:
    print(f"\nVerificacao em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

    for site in sites:
        if verificar_status(site):
            print(f"[OK] {site} esta online.")
        else:
            print(f"[FALHA] {site} esta fora do ar.")
            registrar_falha(site)
            notificar_administrador(site)

    print("Aguardando 10 minutos para a proxima verificacao...")
    time.sleep(INTERVALO_VERIFICACAO)
