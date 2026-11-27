# Exclusão Mútua Distribuída com Apache ZooKeeper

Trabalho final de Sistemas Distribuídos I.
Autor: Lucas Pereira Brito

## O que é

Três (ou mais) processos clientes independentes competem por um mesmo recurso
compartilhado (um arquivo `contador.txt`). A exclusão mútua é feita pelo
Apache ZooKeeper, usando **znodes efêmeros e sequenciais** (sem mutex nem
semáforo local).

## Como funciona o lock

1. O cliente cria um znode `/lock/req-` efêmero e sequencial (a "senha").
2. Lista os filhos de `/lock` em ordem.
3. Se o seu znode é o menor, obtém o lock.
4. Senão, observa (watch) o znode imediatamente anterior e espera ele sumir.
5. Executa a seção crítica (lê o contador, espera 3 s, grava contador + 1).
6. Libera o lock apagando o seu znode.

## Ambiente utilizado

- Windows com WSL2 (Ubuntu)
- Java 17 (OpenJDK)
- Apache ZooKeeper 3.9.5 (modo standalone, porta 2181)
- Python 3 com a biblioteca `kazoo`

## Instalação

Com o ZooKeeper instalado e o servidor ligado (`bin/zkServer.sh start`):

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Execução

Teste 1 (um cliente):

```bash
echo 0 > contador.txt
python cliente.py 1
cat contador.txt
```

Teste 2 (três clientes concorrendo): abra quatro terminais.

No primeiro, o monitor da fila:

```bash
python monitor.py
```

Nos outros três (um comando em cada, trocando o número):

```bash
python cliente.py 1
python cliente.py 2
python cliente.py 3
```

No final, `cat contador.txt` deve mostrar 3.

## Arquivos

- `cliente.py`: cliente que pede, usa e libera o lock.
- `monitor.py`: mostra em tempo real os znodes da fila em `/lock`.
- `requirements.txt`: dependências Python.
