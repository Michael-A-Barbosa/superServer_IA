# 📖 Manual Exemplo de Disparos de Deploy (JSON Payloads)

A API baseada em FastAPI obedece estritamente às chaves do Dicionário "sqls", navegando sobre as confs dos clientes sempre resolvendo de forma nativa e paralela a ordem pré-imposta: `GERENCIAL` > `FISCAL` > `XML`. Note que você pode omitir qualquer ambiente do payload.

> **Dica:** Agora que usamos **FastAPI**, você não precisa usar o `curl` se não quiser! Dê um **start no servidor local** (`python main.py`) e acesse a documentação **[Swagger UI Interativa](http://localhost:5050/docs)** no seu navegador para testar e executar esses payloads visualmente com validação automática!

### Modos Operacionais
- Em `/deploy/individual`: Propriedade especial `"token": "ID_CLIENTE"` ativada e exigida na frente das amarrações `"sqls": {...}`.
- Em `/deploy/mass`: O "token" será ignorado no Json caso esquecido, visto que ele vasculha automaticamente 100% dos relatórios da Conf de clientes ignorando linhas comentadas com `--` ou que faltem `DSN` ou chaves de host. O Pydantic irá garantir a integridade estrutural da requisição.

---

## Cena 1: Deploys Seguros c/ Retorno Primary Keys (`RETURNING`)
Deseja comprovar de imediato se sua SQL refletiu de fato as métricas desejadas no banco de relatórios originais? Encaixe a cláusula "RETURNING campo" direto no comando DDL e ele irá fatiar, encapsular via Cursor.fetchall() em blocos de JSON nativos.

*Endpoint: `POST http://localhost:5050/deploy/individual`*
*(Comando em prompt referenciando o arquivo físico via curl:* `curl.exe -X POST http://localhost:5050/deploy/individual -H "Content-Type: application/json" -d @cenario_1.json`*)*

```json
{
  "token": "E757A5A0F32E4BADB6F75F6C37E... (GUID ALVO)",
  "sqls": {
    "GERENCIAL": [
      "INSERT INTO \"LOG\" (OPERADOR, DATA, TIPO_OPERACAO, OBS) VALUES ('robot01', '19-SEP-2023', 'Excluiu Fatura', NULL) RETURNING ID_LOG;",
      "UPDATE \"LOG\" SET OBS = 'Atualizado Via Deploy API Mass' WHERE ID_LOG = 120 RETURNING ID_LOG, OBS, DATA;"
    ]
  }
}
```

---

## Cena 2: Bypassing Encoding String (`Carga de BLOB em Formato Hexadecimal X'..'`)
Alguns scripts injetam ricas documentações de contratos com acentos maciços. Para escapar das aspas duplas, quebras de linha e mojibakes cruéis, exporte a query originalmente do Database base com suporte Hexadecimal (`TEXTO = X'434F4E54524...`) mantendo a semântica nativa para que json nenhum no meio do caminho corra solto pela web com corrompimentos.

*Endpoint: `POST http://localhost:5050/deploy/mass`*

```json
{
  "sqls": {
    "GERENCIAL": [
      "UPDATE CONFIG_REPORT SET NOME_RELATORIO = 'CONTRATO_DEFAULT', TEXTO = X'434F4E545...A0' WHERE NOME_RELATORIO = 'VENDAS_REPORT_CONTRATO';"
    ]
  }
}
```

---

## Cena 3: Correção de Conflitos Sefaz e Scripts Multi-Layers
O Json suporta Arrays massivos (tipados via Pydantic). Precisa injetar 300 INSERTs sequenciais mas não deseja misturar string no Python? Despeje diretamente os Arrays. A API não comitará a transação até iterar os 300 comandos em paz caso não encontrem nenhuma SQL Malformed lançando Exception no caminho. Se quebrar apenas um cliente `X`, a thread de deploys anotará na hora o Log no subdiretório `/lib/history/` e irá prosseguir sem travar para injetar no Cliente `Y` logo a seguir.

*Endpoint: `POST http://localhost:5050/deploy/mass`*

```json
{
  "sqls": {
    "FISCAL": [
      "UPDATE OR INSERT INTO MEIO_PAGAMENTO_SEFAZ (ID_MEIO_PAG_SEFAZ, CODIGO, DESCRICAO) VALUES (1, '01', 'Dinheiro') MATCHING (ID_MEIO_PAG_SEFAZ);",
      "UPDATE OR INSERT INTO MEIO_PAGAMENTO_SEFAZ (ID_MEIO_PAG_SEFAZ, CODIGO, DESCRICAO) VALUES (5, '05', 'Cartão da Loja (Private Label)') MATCHING (ID_MEIO_PAG_SEFAZ);"
    ],
    "GERENCIAL": [
      "UPDATE PARAMETROS_SYS SET ATIVO = 'S';"
    ]
  }
}
```

---

## Cena 4: Auditoria de Erros com Inteligência Artificial (Log Analyzer)
Precisa entender por que 15 dos seus 80 clientes falharam no Deploy da madrugada? O endpoint Inteligente varre os logs físicos gerados pelo sistema e cospe a solução exata com correções em SQL prontas. Compatível com `?as_json=true` para uso em Dashboards.

*Endpoint: `GET http://localhost:5050/ai/analyze-logs`*
*(Comando de terminal nativo no Windows:)*
```bash
curl.exe -X GET "http://localhost:5050/ai/analyze-logs" -H "Accept: application/json"
```

---

## Cena 5: Geração de Scripts SQL via Áudio (Speech-to-SQL Multimodal)
Use o terminal ou um Client REST para enviar um arquivo de voz bruto (`.mp3`, `.ogg`, `.wav`) e deixe o Google Gemini atuar como seu DBA Sênior, transformando intenção humana em `EXECUTE BLOCK`s indestrutíveis!

*Endpoint: `POST http://localhost:5050/ai/speech-to-deploy`*
*(Comando no prompt do Windows, enviando áudio nativo OGG de WhatsApp:)*
```bash
curl.exe -X POST "http://localhost:5050/ai/speech-to-deploy" -F "audio=@C:\Caminho\Do\Seu\teste.ogg"
```
```json
{
  "transcricao_real": "Cara, adiciona uma tabela de produtos com campo ID por favor.",
  "sql_gerado": "EXECUTE BLOCK AS BEGIN IF (NOT EXISTS(SELECT 1 FROM RDB$RELATIONS WHERE RDB$RELATION_NAME = 'PRODUTOS')) THEN EXECUTE STATEMENT 'CREATE TABLE PRODUTOS (ID INTEGER NOT NULL PRIMARY KEY)'; END;",
  "perigoso": false
}
```

> **🛡️ Auditoria de Segurança Interna Ativada:** Caso o áudio remeta a instruções destrutivas para a base (como `DROP` ou `DELETE` sem restrições), o JSON da resposta marcará a flag `"perigoso": true`. Na mesma fração de segundo, a API intercepta silenciosamente essa métrica e aciona o módulo forense (`lib/logger.py`), forjando uma auditoria oficial salva à parte na árvore `\history_danger_commands\YYYY-MM-DD\Hora_DANGER_SPEECH.json`, salvaguardando a Transcrição Bruta juntamente com a Intenção criminosa (ou desavisada) lida do colaborador.
