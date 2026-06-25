import os

caminho = os.path.abspath("repos")

def gerar_arquivo(nome_arquivo, tamanho_mb):
    tamanho_bytes = tamanho_mb * 1024 * 1024
    chunk_size = 1024 * 1024 
    
    print(f"Gerando arquivo '{nome_arquivo}' com {tamanho_mb} MB...")
    
    with open(os.path.join(caminho, nome_arquivo), 'wb') as f:
        bytes_escritos = 0
        while bytes_escritos < tamanho_bytes:
            escrever_agora = min(chunk_size, tamanho_bytes - bytes_escritos)
            f.write(b'0' * escrever_agora)
            bytes_escritos += escrever_agora
            
    print("Arquivo gerado com sucesso!")


tamanho_desejado = 150
nome_do_arquivo = f"arquivo_{tamanho_desejado}MB.dat"

gerar_arquivo(nome_do_arquivo, tamanho_desejado)