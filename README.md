# 🛰️ Monitor de Sites com Alerta no Telegram

Automação em Python que verifica de tempos em tempos se uma lista de sites está no ar e respondendo rápido. Se algum cair, devolver erro ou ficar lento, eu recebo um alerta no Telegram na hora.

## 1. Sobre o Projeto e Problema Resolvido

**O problema:** eu só descobria que um site/serviço que uso estava fora do ar quando tentava acessar e não funcionava. Ficar abrindo cada site manualmente para conferir é repetitivo e ninguém faz isso o tempo todo.

**O ganho:** a verificação roda sozinha a cada 5 minutos. Quando algo dá errado, o aviso chega no celular, e eu fico sabendo antes de precisar do serviço.

> ✏️ *Adapte este parágrafo com a sua história real (ex.: o site da faculdade, um servidor do trabalho, o roteador de casa).*

## 2. Arquitetura e Fluxo de Funcionamento

```
┌──────────────────┐     ┌───────────────────────────────┐     ┌──────────────────┐
│     GATILHO      │     │        PROCESSAMENTO          │     │      SAÍDA       │
│                  │     │                               │     │                  │
│ schedule: a cada │ ──► │ 1. Lê a lista em config.json  │ ──► │ API do Telegram  │
│ X minutos        │     │ 2. Faz GET HTTP em cada site  │     │ (sendMessage)    │
│                  │     │ 3. Analisa status e latência  │     │ → alerta no      │
│                  │     │ 4. Filtra só os problemas     │     │   celular        │
└──────────────────┘     └───────────────────────────────┘     └──────────────────┘
```

Regras de análise para cada site:

| Situação                         | Resultado          |
|----------------------------------|--------------------|
| Status HTTP 200–399 e rápido     | ✅ OK (sem alerta) |
| Status HTTP 400 ou maior         | 🔴 Erro HTTP       |
| Demorou mais que o limite (ms)   | 🔴 Lento           |
| Não respondeu em 10 s            | 🔴 Timeout         |
| Não conectou (DNS, rede, etc.)   | 🔴 Fora do ar      |

Se não houver nenhum problema, nenhuma mensagem é enviada (para não gerar spam).

## 3. Tecnologias e APIs Utilizadas

- **Python 3**
- **requests**: requisições HTTP/HTTPS (para os sites e para o Telegram)
- **schedule**: agendamento da execução periódica
- **python-dotenv**: leitura das credenciais do arquivo `.env`
- **JSON**: formato do arquivo de configuração e das respostas da API do Telegram
- **Telegram Bot API**: envio das notificações (autenticação por token do bot)

## 4. Pré-requisitos e Como Executar

**Pré-requisitos:** Python 3.10+ e uma conta no Telegram.

**1) Clonar o repositório e instalar as dependências**
```bash
git clone https://github.com/SEU_USUARIO/monitor-sites.git
cd monitor-sites
pip install -r requirements.txt
```

**2) Criar o bot no Telegram**
1. No Telegram, abra uma conversa com o **@BotFather** e envie `/newbot`.
2. Escolha um nome e ele te dá um **token**. Guarde esse token.
3. Abra uma conversa com o seu bot novo e mande qualquer mensagem (ex.: "oi").
4. No navegador, acesse `https://api.telegram.org/bot<SEU_TOKEN>/getUpdates` e copie o número em `"chat":{"id": ...}`. Esse é o seu **chat id**.

**3) Configurar as variáveis de ambiente**
```bash
cp .env.example .env
```
Abra o `.env` e preencha `TELEGRAM_BOT_TOKEN` e `TELEGRAM_CHAT_ID`.

**4) Escolher os sites** no `config.json` (nome, URL, intervalo e limite de lentidão).

**5) Executar**
```bash
python monitor.py
```

## 5. Demonstração (Resultados)

> 📸 *Coloque aqui um print do terminal rodando e um print do alerta chegando no Telegram.*

Exemplo de saída no terminal:
```
Monitor iniciado: verificando a cada 5 minuto(s). Ctrl+C para parar.

[14:30:00] Verificando 3 sites...
  OK       Google (180 ms)
  OK       GitHub (350 ms)
  PROBLEMA Site Teste está fora do ar (erro de conexão)
  -> Alerta enviado no Telegram
```

Mensagem recebida no Telegram:
```
⚠️ ALERTA DO MONITOR

🔴 Site Teste está fora do ar (erro de conexão)
```

## 6. Melhorias Futuras (Roadmap)

- [ ] Avisar só quando o estado **muda** (caiu / voltou), para não repetir o mesmo alerta a cada 5 minutos.
- [ ] Salvar o histórico de latência em uma planilha ou banco SQLite para gerar gráficos.
- [ ] Rodar em um container Docker para ficar ligado 24h em um servidor/Raspberry Pi.
