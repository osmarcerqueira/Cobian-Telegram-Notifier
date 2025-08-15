# -*- coding: utf-8 -*-
import sys
import requests
import re
import os
from datetime import datetime

# === INFORMAÇÕES DO SEU TELEGRAM ===
BOT_TOKEN = "**********************"
CHAT_ID = "******************"
# ===================================

# === CAMINHO DO DIRETÓRIO DE LOGS DO COBIAN ===
LOG_DIRECTORY_PATH = "C:\\Program Files (x86)\\Cobian Backup 11\\Logs"
# ==========================================

def read_last_backup_status():
    """Lê o log do Cobian e retorna o status do último backup."""
    
    # Constrói o nome do arquivo de log do dia atual
    today = datetime.now().strftime("%Y-%m-%d")
    log_file_name = f"log {today}.txt"
    log_file_path = os.path.join(LOG_DIRECTORY_PATH, log_file_name)
    
    # Lista de codificações a serem testadas
    encodings_to_try = ['utf-8', 'utf-16', 'latin-1', 'cp1252']

    try:
        content = None
        # Tenta abrir o arquivo com cada codificação
        for encoding in encodings_to_try:
            try:
                with open(log_file_path, 'r', encoding=encoding) as file:
                    content = file.readlines()
                    break # Se a leitura for bem-sucedida, saia do loop
            except UnicodeDecodeError:
                continue # Tente a próxima codificação se houver um erro de decodificação

        if content:
            for line in reversed(content):
                # Procura por uma linha que indique o término do backup
                if "** Backup terminado para a tarefa" in line:
                    # Usa uma expressão regular para encontrar o nome da tarefa e o número de erros
                    # Corrigido para remover o '.' antes de 'Erros:'
                    match = re.search(r"Backup terminado para a tarefa \"(.*?)\".* Erros: (\d+)\.", line)
                    if match:
                        task_name = match.group(1)
                        errors = int(match.group(2))
                        return task_name, errors
    except FileNotFoundError:
        return "Erro", 999
    except Exception as e:
        return f"Erro ao ler log: {e}", 999
    return None, None

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    try:
        requests.post(url, json=payload)
        print("Mensagem enviada com sucesso para o Telegram!")
    except requests.exceptions.RequestException as e:
        print(f"Erro ao enviar mensagem para o Telegram: {e}")

if __name__ == "__main__":
    task_name, errors = read_last_backup_status()
    
    if task_name and errors is not None:
        if errors == 0:
            message_text = f"✅ Backup da tarefa '{task_name}' concluído com sucesso!"
        else:
            message_text = f"❌ O backup da tarefa '{task_name}' falhou. Erros: {errors}.\n\nVerifique o log do Cobian para mais detalhes."
        
        send_telegram_message(message_text)
    else:
        send_telegram_message(f"❌ Erro ao obter status do último backup do Cobian. Verifique o log do sistema.")