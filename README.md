# easyTechDeployer API

API Python focada na execução de scripts em banco de dados Firebird de forma distribuída (Mass Deploy) ou individualizada (Single Token). A arquitetura é construída sobre **FastAPI** e **Pydantic**.
**NOVO**: Possui integração profunda e nativa com o **Google Gemini 2.5 (Multimodal)**, permitindo Inteligência Artificial embarcada para auditoria automática de Log de Falhas e conversão de Áudio natural para scripts Firebird dinâmicos!
**SEGURANÇA (AUDIT-LOCK)**: A IA intercepta intenções destrutivas na voz (ex: `DROP` ou `DELETE`), disparando uma flag `perigoso: true` e arquivando a gravação fisicamente em uma pasta cofre paralela (`history_danger_commands/`) para análise forense por supervisores.

## 🛠️ Tutorial de Implantação (Lembrança Cautelosa)

Ao migrar este projeto para um novo servidor de produção, atente-se sempre às rotinas de isolamento (Evite instalar extensões globalmente na máquina Windows). Siga os trilhos nativos:

### 1. Clonando ou Movendo

Certifique-se de que a árvore de diretórios oficial `easyTechDeployer` do projeto foi transportada íntegra para o SSD de produção (Ex: `D:\EASYTECH\easyTechDeployer`).

### 2. Criar o Ambiente Virtual Automático (VENV)

Exige **Python 3.7+**. Abra o Command Prompt (CMD) com privilégios na pasta `easyTechDeployer` (raiz do script) e crie uma bolha para instalar o FastAPI e derivados sem afetar scripts mais recentes do computador:

```bash
py -m venv venv
```

_(Caso o comando `py` falhe ou o Windows reclame do Alias, force pelo binário cravado: `C:\Sua\Instalacao\Python3\python.exe -m venv venv`)_

### 3. Ativar a VENV e Injetar Bibliotecas

Gatilhe o modo isolado no terminal. A palavra `(venv)` deverá obrigatoriamente surgir na margem esquerda da sua linha de digitação.

```bash
.\venv\Scripts\activate
```

Logo após certificar-se da ativação da VENV, instale as dependências (que incluem FastAPI, Uvicorn, Pydantic e o driver do Firebird):

```bash
pip install -r requirements.txt
```

### 4. Endereçamento, Conexão e Chaves da IA (ENV)

- A extração das chaves dos BDs baseiam-se em uma leitura de Dicionário conf oficial do programa.
- **Arquivo `.env`**: Na raiz do seu projeto, é OBRIGATÓRIO possuir um arquivo `.env` contendo a chave de comunicação do Google Cloud para ativar o cérebro da Inteligência Artificial:
  ```env
  GEMINI_API_KEY=AIzaSy...Sua_Chave_AQUI
  ```
- O sistema tentará por padrão puxar a sua variável local de deploy `SUPERSERVICE_CONFIGPATH`.
- Abra `database/db_connect.py` antes do startup para verificar qual é a fonte que está ativada. Pode-se forçar localmente via `config_path = r'C:\conf\conf'`.

### 5. Startando a Máquina e Logger Audit

Levante normalmente o App mantendo aquele mesmo terminal `(venv)` ativo. O servidor Uvicorn (ASGI) subirá internamente na porta `5050`. Minimizar a aba manterá o motor operando silenciosamente debaixo dos panos.

```bash
python main.py
```

> 💡 **Dica:** O FastAPI gera documentação iterativa automática. Acesse **http://localhost:5050/docs** no navegador do escopo para explorar visualmente as rotas e executar simulações de Deploys!

_(Todos os logs e relatórios JSON dos deploys rodados a partir daqui serão auditados e materializados automaticamente todo santo dia separados na árvore interna `\lib\history\YYYY-MM-DD\00h00m00s_.json` criada pelas bibliotecas utilitárias do sistema)._

---

### 6. Estrutura e Formação do Dicionário `.conf` (Tokens Globais)

Todo o ecossistema do Deployer mapeia puramente uma lista base de chaves de clientes extraída de um grande Dicionário Padrão legado do projeto (o seu `.conf`). Cada chave Master (chamada de **Token**) congrega sob si a url e as portas dos bancos operacionais daquele ambiente.

**🛡️ Regra de Validação do Token (Regex):**
Para garantir impermeabilidade durante as varreduras de injeção em massa, todo `token` enviado à API passará obrigatoriamente por uma validação estrita base implementada nos serviços FastAPI. Ele deve ser um **GUID de 32 caracteres Hexadecimais em formato Uppercase** (Letras maiúsculas sem espaços ou traços).

- Válidos e injetáveis na fila: `E757A5A0F32E4BADB6F75F6C37E94C54`
- Barrados e ignorados na fila: `--E757A5A0F32...` (_A API usa propositalmente o traço para ler e isolar quebras ou bancos paralisados dentro da massa_).

**Visualização Exemplo de um arquivo Configuration Base (`C:\conf\conf`):**
(Note que em conexões, o Python executará primariamente o login e senha configurados na árvore específica do Token; caso algum parâmetro de Password falte no Dicionário, a biblioteca embutirá genericamente `masterkey` no conector de fallback).

```json
{
  "webService_port": 1501,
  "version": "1.3.3",
  "nb-token": "cf2bfe4044ac4aaa957d94fb7c1cec71",

  "--E757A5A0F32E4BADB6F75F6C37E94C54": {
    "empresa": "Moveis (Traçado / Inválido / Pulado no Deploy em Massa)",
    "Database": "192.168.2.110:/home/ubuntu/banco/cm/bcnet.fdb",
    "Database_Mongo": "192.168.2.104",
    "Database_Fiscal": "18.231.170.78:fisc",
    "Database_XML": "18.231.170.78:xml",
    "Port": 3050,
    "User_Name": "SYSDBA",
    "Password": "masternet"
  },

  "E757A5A0F32E4BADB6F75F6C37E94C54": {
    "empresa": "Moveis (Homologado para Deploy)",
    "Database": "127.0.0.1:C:/PROGRAMACAO/banco/cm/CM_GER.FDB",
    "Database_Fiscal": "127.0.0.1:C:/PROGRAMACAO/banco/cm/CM_FISC.fdb",
    "Database_XML": "127.0.0.1:C:/PROGRAMACAO/banco/XML.FDB",
    "Port": 3050,
    "User_Name": "SYSDBA",
    "Password": "masterkey",
    "Database_Mongo": "127.0.0.1",
    "api_fiscal": "127.0.0.1:8080",
    "Processa_MDFe": true
  },

  "188929631BF344A49CD2EFC62E9DF001": {
    "empresa": "Casas-mobile",
    "Database": "127.0.0.1:C:/PROGRAMACAO/banco/bcnet.FDB",
    "Database_Fiscal": "127.0.0.1:C:/PROGRAMACAO/banco/NB_FISCAL.FDB",
    "Database_XML": "127.0.0.1:C:/PROGRAMACAO/banco/XML.FDB",
    "Port": 3050,
    "User_Name": "SYSDBA",
    "Password": "masterkey"
  }
}
```
