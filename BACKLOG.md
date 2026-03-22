# Backlog de Futuras Evoluções (easyTechDeployer)

Este documento centraliza as discussões de aprimoramento contínuo sugeridas para o ecossistema, separadas por prioridade ou viabilidade arquitetural.

- [x] **1. Migração para FastAPI e Servidor de Produção**
  - Construção da arquitetura limpa e utilização do `uvicorn` para lidar com requisições assíncronas modernas de forma segura no Windows, substituindo o servidor de desenvolvimento do Flask. *(Concluído)*
- [ ] **2. Middlewares de Autenticação na API (Key Header)**
  - Adicionar proteção global (Dependencies no FastAPI) que exija estritamente o cabeçalho `Authorization: Bearer <token_mestre>` nos Headers para evitar injeções ou acionamentos internos por terceiros.
- [x] **3. COMPACTAÇÃO E ARQUIVAMENTO DOS LOGS LIGADA AO GARBAGE (CONCLUÍDO)**
  - Desenvolver varredura que comprima em Zips gigantes as subpastas em `/history/` que passem de 30 dias de idade, ao invés de apagá-las cruamente. Reduz drasticamente o peso do disco e mantém o histórico de deploy eterno seguro.
- [x] **4. ATOMICIDADE DE TRANSAÇÕES NO FIREBIRD (CONCLUÍDO)**
  - Forçar `db.rollback()` estrutural perante qualquer catch de exception no loop de inserts para garantir estrita reversão de Arrays DDL malformados.
- [x] **5. VALIDAÇÃO DE PAYLOAD E SANITIZAÇÃO DE SQL (CONCLUÍDO)**
  - Schema: Modelos Pydantic (`DeployIndividualRequest`, `DeployMassRequest`) previnem exceções dinâmicas bloqueando requisições malformadas na raiz.
  - Segurança SQL: Barrar sentenças destrutivas genéricas explícitas em string (como `DROP`, `DELETE` solto, ou `UPDATE` que não possua a cláusula obrigatória `WHERE`).
- [x] **6. INTEGRAÇÃO NATIVA DE INTELIGÊNCIA ARTIFICIAL (CONCLUÍDO)**
  - Rota de **Log Analyzer**: Capacidade nativa do back-end varrer os históricos `.json` do dia, enviando os bloqueios de Deploying para a IA interpretar e sugerir scripts SQL paliativos.
  - Rota de **Speech-to-SQL**: Arquitetura Multimodal (Upload de Áudio) transcrevendo narrativas corporativas ou DevOps cruas diretamente para Querys Estruturais Seguras.
- [ ] **7. Interface Gráfica e/ou Bot de WhatsApp**
  - Conectar as recém-criadas rotas de Inteligência Artificial e de Disparo Massivo a um Dashboard React/Vue, ou habilitar um bot de WhatsApp para permitir que diretores disparem comandos de voz pelo celular autenticadamente.
