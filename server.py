import socket
import threading
from config import SERVER_IP, SERVER_PORT
import os
import hashlib

DIRETORIO_BASE = os.path.abspath("repos")

def validar_caminho_arquivo(nome_arquivo):
    caminho_solicitado = os.path.join(DIRETORIO_BASE, nome_arquivo)
    caminho_absoluto = os.path.abspath(caminho_solicitado)
    
    if os.path.commonpath([DIRETORIO_BASE, caminho_absoluto]) == DIRETORIO_BASE:
        if os.path.isfile(caminho_absoluto):
            return caminho_absoluto
    
    return None

def handle_client(client):
    try:
        while True:
            data = client.recv(1024)
            if not data:
                break

            mensagem = data.decode()
            partes = mensagem.split("|", 1)
            comando = partes[0]

            if comando == "GET":
                nome_arquivo = partes[1]
                caminho_arquivo = validar_caminho_arquivo(nome_arquivo)
                if caminho_arquivo:
                    tamanho_arquivo = os.path.getsize(caminho_arquivo)
                    client.send(f"OK|{tamanho_arquivo}".encode())

                    client.recv(1024)

                    sha256 = hashlib.sha256()
                    with open(caminho_arquivo, 'rb') as f:
                        while True:
                            chunk = f.read(1024)
                            if not chunk:
                                break
                            sha256.update(chunk)
                            client.send(chunk)
                    hash_final = sha256.hexdigest()
                    client.send(f"\nHash SHA-256 do arquivo: {hash_final}".encode())
                else:
                    client.send("ERRO".encode())
            
            elif comando == "CHAT":
                mensagem_chat = partes[1]
                for c in clients:
                    if c != client:
                        try:
                            c.send(f"CHAT|{mensagem_chat}".encode())
                        except:
                            clients.remove(c)
    except:
        pass
    finally:
        if client in clients:
            clients.remove(client)
        client.close()

def receive_connections():
    print(f'Servidor escutando em {SERVER_IP}:{SERVER_PORT}')
    try:
        while True:
            try:
                client, addr =  server.accept()
                print(f'Conexão estabelecida com {addr}')
                clients.append(client)

                thread = threading.Thread(target=handle_client, args=(client,))
                thread.start()
            except socket.timeout:
                continue
    except KeyboardInterrupt:
        print("Servidor encerrado.")
        server.close()
    finally:
        server.close()
        for c in clients:
            c.close()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((SERVER_IP, SERVER_PORT))
server.listen()
server.settimeout(1.0)

clients = []

receive_connections()