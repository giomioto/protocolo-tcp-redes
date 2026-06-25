import socket
import threading
from config import SERVER_IP, SERVER_PORT
import hashlib
import os
import time

caminho = os.path.abspath("recebidos")

downloading = False
dentro_do_chat = False
historico_chat = []

def receive_messages(client):
    global downloading, dentro_do_chat
    try:
        while True:
            if downloading:
                time.sleep(0.1)
                continue
            try:
                data = client.recv(1024)
                if not data:
                    break
                mensagem = data.decode().strip()
                if mensagem.startswith("CHAT|"):
                    texto = mensagem.split('|', 1)[1].strip()
                    historico_chat.append(texto)
                    
                    if dentro_do_chat:
                        print(texto)
                    else:
                        print("\n[!] Nova mensagem no chat! Acesse a opção 2 para ver.")
                        print("Escolha uma opção: ", end="", flush=True)
            except socket.timeout:
                pass
    except:
        pass

def send_chat_message(client):
    global dentro_do_chat
    dentro_do_chat = True
    
    meu_id = f"Cliente-{client.getsockname()[1]}"
    
    os.system('cls' if os.name == 'nt' else 'clear')
    print("======= SALA DE CHAT =======")
    print("Digite 'sair' para voltar ao menu principal.\n")
    
    for msg in historico_chat[-15:]:
        print(msg)
        
    while True:
        mensagem = input()
        if mensagem.strip().lower() == "sair":
            break
        
        if mensagem.strip():
            client.send(f"CHAT|{meu_id}: {mensagem.strip()}".encode())
            historico_chat.append(f"Você: {mensagem.strip()}")

    dentro_do_chat = False
    os.system('cls' if os.name == 'nt' else 'clear')

def request_file(client):
    global downloading
    arquivo = input("Digite o nome do arquivo a ser baixado: ")
    
    downloading = True
    time.sleep(0.6)
    client.settimeout(None)
    
    client.send(f"GET|{arquivo}".encode())
    
    data = client.recv(1024)
    if data.decode().strip() == "ERRO":
        print("Arquivo não encontrado no servidor ou acesso negado.")
        downloading = False
        client.settimeout(0.5)
        input("\nPressione Enter para continuar...")
        os.system('cls' if os.name == 'nt' else 'clear')
        return
    
    status, tamanho = data.decode().strip().split("|")
    print(f"Recebendo arquivo de {tamanho} bytes...")

    client.send("PRONTO".encode())
    recebido = 0
    sha256 = hashlib.sha256()

    with open(os.path.join(caminho, f"recebido_{arquivo}"), 'wb') as f:
        while recebido < int(tamanho):
            bytes_restantes = int(tamanho) - recebido
            tamanho_chunk = min(1024, bytes_restantes)
            
            chunk = client.recv(tamanho_chunk)
            if not chunk:
                break
            f.write(chunk)
            sha256.update(chunk)
            recebido += len(chunk)
            
    hash_final = sha256.hexdigest()
    print(f"Hash SHA-256 do arquivo recebido: {hash_final}")
    
    hash_servidor = client.recv(1024).decode().strip().split(": ")[1]
    print(f"Hash SHA-256 do arquivo no servidor: {hash_servidor}")

    print("Arquivo recebido com sucesso." if hash_final == hash_servidor else "Erro na transferência.")
    
    downloading = False
    client.settimeout(0.5)
    input("\nPressione Enter para continuar...")
    os.system('cls' if os.name == 'nt' else 'clear')

def load_menu():
    print(f'Conectado ao servidor {SERVER_IP}:{SERVER_PORT}')
    print("\n======= Menu =======")
    print("1. Solicitar arquivo")
    print("2. Acessar chat")
    print("3. Sair")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((SERVER_IP, SERVER_PORT))
    client.settimeout(0.5)

    receive_thread = threading.Thread(target=receive_messages, args=(client,))
    receive_thread.daemon = True
    receive_thread.start()

    try:
        while True:
            load_menu()
            opcao = input("Escolha uma opção: ")

            if opcao == "1":
                request_file(client)
            elif opcao == "2":
                send_chat_message(client)
            elif opcao == "3":
                client.close()
                break
            else:
                print("Opção inválida.")
                time.sleep(1)
                os.system('cls' if os.name == 'nt' else 'clear')
    except KeyboardInterrupt:
        print("\nConexão encerrada.")
        client.close()
    finally:
        client.close()