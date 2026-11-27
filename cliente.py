import os
import sys
import time
import random
import threading
from datetime import datetime

from kazoo.client import KazooClient

ZK_HOST = "127.0.0.1:2181"
LOCK_PATH = "/lock"
ARQUIVO = "contador.txt"


def log(cid, msg):
    agora = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"[{agora}] Cliente {cid}: {msg}", flush=True)


def adquirir_lock(zk, cid):
    # 1) Pega a "senha": znode efemero + sequencial
    caminho = zk.create(f"{LOCK_PATH}/req-", ephemeral=True, sequence=True)
    meu_nome = caminho.split("/")[-1]
    log(cid, f"pediu o lock e recebeu a senha {meu_nome}")

    while True:
        # 2) Olha a fila inteira, em ordem
        filhos = sorted(zk.get_children(LOCK_PATH))
        posicao = filhos.index(meu_nome)

        # 3) Se a minha senha e a menor, a vez e minha
        if posicao == 0:
            log(cid, "OBTEVE o lock")
            return caminho

        # 4) Senao, espera a senha logo antes da minha sumir
        anterior = filhos[posicao - 1]
        log(cid, f"aguardando (esperando {anterior} sair)")
        evento = threading.Event()
        existe = zk.exists(f"{LOCK_PATH}/{anterior}", watch=lambda e: evento.set())
        if existe:
            evento.wait()


def liberar_lock(zk, caminho, cid):
    zk.delete(caminho)
    log(cid, "LIBEROU o lock")


def secao_critica(cid):
    log(cid, ">>> ENTROU na secao critica")
    valor = 0
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO) as f:
            texto = f.read().strip()
            valor = int(texto) if texto else 0
    time.sleep(3)  # simula trabalho
    with open(ARQUIVO, "w") as f:
        f.write(str(valor + 1))
    log(cid, f"contador atualizado: {valor} -> {valor + 1}")
    log(cid, "<<< SAIU da secao critica")


def main():
    cid = sys.argv[1] if len(sys.argv) > 1 else "?"

    zk = KazooClient(hosts=ZK_HOST)
    zk.start()
    log(cid, "conectado ao ZooKeeper")
    zk.ensure_path(LOCK_PATH)

    try:
        time.sleep(random.uniform(0, 1))  # intervalos proximos
        caminho = adquirir_lock(zk, cid)
        try:
            secao_critica(cid)
        finally:
            liberar_lock(zk, caminho, cid)
    finally:
        zk.stop()
        zk.close()
        log(cid, "desconectado")


if __name__ == "__main__":
    main()
