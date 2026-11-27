"""
Monitor de Sites com alerta no Telegram

Fluxo:  GATILHO (a cada X minutos)  ->  PROCESSAMENTO (testa os sites)  ->  SAÍDA (alerta no Telegram)
"""

import json
import os
import time

import requests                 # faz as requisições HTTP
import schedule                 # agenda a execução de tempos em tempos
from dotenv import load_dotenv  # lê o arquivo .env

# ---------------------------------------------------------------------------
# 1. CREDENCIAIS: vêm do arquivo .env, nunca escritas direto no código
# ---------------------------------------------------------------------------
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def carregar_config():
    """Lê o config.json e devolve um dicionário Python."""
    with open("config.json", encoding="utf-8") as arquivo:
        return json.load(arquivo)


# ---------------------------------------------------------------------------
# 2. INTEGRAÇÃO 1: testa um site via HTTP
#    Devolve None se estiver tudo OK, ou um texto descrevendo o problema.
# ---------------------------------------------------------------------------
def checar_site(site, limite_ms):
    nome = site["nome"]
    try:
        resposta = requests.get(site["url"], timeout=10)
        tempo_ms = int(resposta.elapsed.total_seconds() * 1000)

        # Códigos 4xx (erro do cliente) e 5xx (erro do servidor) = problema
        if resposta.status_code >= 400:
            problema = f"{nome} respondeu com erro HTTP {resposta.status_code}"
        # Respondeu, mas demorou mais que o limite = lento
        elif tempo_ms > limite_ms:
            problema = f"{nome} está lento ({tempo_ms} ms)"
        else:
            print(f"  OK       {nome} ({tempo_ms} ms)")
            return None

    except requests.exceptions.Timeout:
        problema = f"{nome} não respondeu em 10 s (timeout)"
    except requests.exceptions.RequestException:
        problema = f"{nome} está fora do ar (erro de conexão)"

    print(f"  PROBLEMA {problema}")
    return problema


# ---------------------------------------------------------------------------
# 3. INTEGRAÇÃO 2: envia a mensagem para a API do Telegram
# ---------------------------------------------------------------------------
def enviar_telegram(texto):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    dados = {"chat_id": TELEGRAM_CHAT_ID, "text": texto}

    try:
        resposta = requests.post(url, json=dados, timeout=10)
        resultado = resposta.json()  # o Telegram responde em JSON

        if resultado.get("ok"):
            print("  -> Alerta enviado no Telegram")
        else:
            print(f"  -> Telegram recusou: {resultado.get('description')}")

    except requests.exceptions.RequestException as erro:
        print(f"  -> Falha ao falar com o Telegram: {erro}")


# ---------------------------------------------------------------------------
# 4. PROCESSAMENTO: testa todos os sites, filtra só os problemas e monta o alerta
# ---------------------------------------------------------------------------
def verificar_todos():
    config = carregar_config()
    print(f"\n[{time.strftime('%H:%M:%S')}] Verificando {len(config['sites'])} sites...")

    problemas = []
    for site in config["sites"]:
        problema = checar_site(site, config["limite_lentidao_ms"])
        if problema:                 # filtro: guarda só o que deu errado
            problemas.append(problema)

    if problemas:
        linhas = [f"🔴 {p}" for p in problemas]
        mensagem = "⚠️ ALERTA DO MONITOR\n\n" + "\n".join(linhas)
        enviar_telegram(mensagem)
    else:
        print("  Tudo no ar, nenhum alerta enviado.")


# ---------------------------------------------------------------------------
# 5. GATILHO: roda uma vez agora e depois a cada X minutos
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("Erro: preencha TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID no arquivo .env")
        raise SystemExit(1)

    intervalo = carregar_config()["intervalo_minutos"]
    print(f"Monitor iniciado: verificando a cada {intervalo} minuto(s). Ctrl+C para parar.")

    verificar_todos()
    schedule.every(intervalo).minutes.do(verificar_todos)

    while True:
        schedule.run_pending()
        time.sleep(1)
