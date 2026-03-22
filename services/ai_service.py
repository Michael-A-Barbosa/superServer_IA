import os
import json
import tempfile
from typing import Union
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Carrega variáveis de ambiente do .env, caso exista (útil para desenvolvimento local seguro)
load_dotenv()

def get_client() -> genai.Client:
    # Puxa a chave do ambiente de forma 100% segura
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    if not GEMINI_API_KEY:
        raise ValueError("A chave GEMINI_API_KEY não foi encontrada nas variáveis de ambiente nem no arquivo .env.")
    
    # Inicializa o cliente na nova SDK (google-genai)
    return genai.Client(api_key=GEMINI_API_KEY)

def analyze_deploy_logs(logs_data: list, as_json: bool = False) -> Union[str, dict]:
    """
    Recebe uma lista de logs de erro do deploy de hoje e usa o modelo do Google Gemini
    para gerar um resumo legível e com sugestões de correção SQL.
    Se as_json for True, garante que a saída seja um dicionário Python (JSON estruturado).
    """
    client = get_client()
    
    # Prepara o prompt formatado mandando todo o contexto json cru dos erros listados
    prompt = f"""
    Atue como um Engenheiro de DevOps e Administrador de Bancos de Dados Firebird (DBA).
    Abaixo está um histórico em JSON contendo exclusivamente os erros ocorridos durante o disparo de scripts SQL em massa para diversos clientes.
    
    Sua missão é:
    1. Analisar os logs (focando nos campos 'message', 'status' ou 'erro').
    2. Agrupar falhas similares que ocorreram em vários clientes diferentes.
    3. Explicar o provável motivo do erro em Firebird SQL.
    4. Sugerir o trecho de código SQL corretivo para resolver o impasse.
    
    Responda em Markdown, de forma clara, objetiva e em Português do Brasil.
    
    LOGS DE ERRO BRUTOS:
    {json.dumps(logs_data, ensure_ascii=False, indent=2)}
    """
    
    # Adicionando instruções restritas de payload caso o Front-End tenha pedido arquitetura de Dashboard (JSON)
    if as_json:
        prompt += """
        
        CRÍTICO: IGNORE a instrução do Markdown acima. Você DEVE retornar EXCLUSIVAMENTE um objeto JSON válido.
        Siga rigorosamente esta estrutura de payload:
        {
          "resumo_geral": "descrição simples de 1 linha de tudo que houve",
          "erros_diagnosticados": [
            {
               "tipo_erro": "ex: Coluna Já Existe (SQLCODE -204)",
               "clientes_afetados": ["token1", "token2"],
               "motivo": "ex: tentar criar coluna já existente",
               "sql_recomendado": "código SQL exato de correção, ou nulo caso o erro seja de infraestrutura",
               "recomendacao_infra": "texto para devops (caminhos, permissões), ou nulo se for possível resolver só com SQL"
            }
          ]
        }
        """
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        
        try:
            return json.loads(response.text)
        except json.JSONDecodeError:
            clean_json = response.text.replace('```json', '').replace('```', '').strip()
            return json.loads(clean_json)
    else:
        # Modo Padrão (Markdown de Chat)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text

def generate_sql_from_audio(audio_bytes: bytes, mime_type: str, as_json: bool = False) -> Union[str, dict]:
    """
    Recebe os bytes do arquivo de áudio e solicita ao Gemini a transcrição e 
    a geração do payload de SQL correspondente na mesma requisição multimodal.
    Suporta as_json=True para payloads JSON de sistema, ou False para Markdown.
    """
    client = get_client()
    
    prompt = """
    Abaixo você receberá um arquivo de áudio anexado na requisição (voice message).
    Você é um Arquiteto de Software, Especialista em infraestrutura e DBA Firebird Sênior.
    Aja como o cérebro interpretador do sistema. O usuário vai descrever uma solicitação para a 
    arquitetura do banco de dados (ex: 'Adiciona uma coluna de e-mail na tabela de clientes').
    
    Seu trabalho é ouvir o áudio até o final, entender a intenção e gerar o SQL exato para o Firebird.
    """
    
    if as_json:
        prompt += """
        Você DEVE retornar EXCLUSIVAMENTE um objeto JSON válido (sem blocos de código/markdown de fora).
        Estrutura obrigatória:
        {
          "transcricao_real": "Transcrição literal e exata.",
          "intencao_identificada": "O que você deduziu matematicamente.",
          "sql_gerado": "O código SQL puro e formatado para execução. Use EXECUTE BLOCK se precisar.",
          "perigoso": true/false, // Avalie se é um comando crítico.
          "sqls_dict_payload": {
             "gerencial": [
                "coloque a sua string SQL crua aqui, pronta pro JSON do Mass Deploy"
             ]
          }
        }
        """
    
    # Cria um arquivo físico temporário para a API File do Google
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        tmp_file.write(audio_bytes)
        tmp_path = tmp_file.name
        
    try:
        # Faz upload nativo pros servidores do Gemini via nova SDK
        audio_file = client.files.upload(file=tmp_path, config={'mime_type': mime_type})
        
        try:
            if as_json:
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=[prompt, audio_file],
                    config=types.GenerateContentConfig(response_mime_type="application/json")
                )
                try:
                    return json.loads(response.text)
                except json.JSONDecodeError:
                    clean_json = response.text.replace('```json', '').replace('```', '').strip()
                    return json.loads(clean_json)
            else:
                prompt += """
                Responda num tom de Assistente de IA cordial formatando sua saída em Markdown estruturado legível para humanos. 
                Mostre o SQL dentro de blocos de código, avise se for uma operação muito destrutiva e cite exatamente o que você entendeu do contexto do áudio.
                """
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=[prompt, audio_file]
                )
                return response.text
                
        finally:
            try:
                client.files.delete(name=audio_file.name)
            except Exception:
                pass
            
    except Exception as e:
        raise RuntimeError(f"Erro profundo no processamento acústico pelo Gemini: {str(e)}")
    finally:
        # Apaga o binário temporário do servidor (HD/SSD local)
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
