import time
from datetime import datetime

from kazoo.client import KazooClient

zk = KazooClient(hosts="127.0.0.1:2181")
zk.start()
zk.ensure_path("/lock")
print("Monitorando /lock (Ctrl+C para sair)", flush=True)

ultimo = None
try:
    while True:
        filhos = sorted(zk.get_children("/lock"))
        if filhos != ultimo:
            agora = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            print(f"[{agora}] fila em /lock: {filhos}", flush=True)
            ultimo = filhos
        time.sleep(0.2)
except KeyboardInterrupt:
    pass
finally:
    zk.stop()
    zk.close()
