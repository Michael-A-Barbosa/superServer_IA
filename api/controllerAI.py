import os
import json
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional

from services.ai_service import analyze_deploy_logs, generate_sql_from_audio

# Sobe dois níveis (api/ -> raiz) para localizar a pasta geral history/
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
history_dir = os.path.join(base_dir, 'history')

router = APIRouter(
    prefix="/ai",
    tags=["Integração AI"]
)

@router.get("/analyze-logs")
def analyze_logs_endpoint(date: Optional[str] = None, as_json: bool = False):
    """
    Varre a pasta de histórico de um dia específico (padrão hoje) 
    buscando logs com falhas e gera uma análise inteligente com Google Gemini.
    Suporta as_json=True para retornar um JSON estruturado para Dashboards,
    ou as_json=False (padrão) para retornar Markdown para interfaces de Chat.
    """
    # Usa a data passada no painel ou busca automaticamente os de hoje
    target_date = date if date else datetime.now().strftime('%Y-%m-%d')
    day_dir = os.path.join(history_dir, target_date)
    
    if not os.path.exists(day_dir):
        return {"status": "info", "message": f"Nenhum histórico encontrado para a data {target_date}."}
        
    error_logs = []
    
    try:
        # Lê todos os arquivos JSON da pasta do dia de deploy
        for filename in os.listdir(day_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(day_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    log_data = json.load(f)
                    
                    # Filtro 1: Deploys individuais que explodiram total
                    if log_data.get("deploy_type") == "individual_error":
                        error_logs.append(log_data)
                        
                    # Filtro 2: Buscar bases estouradas dentro de um json de Deploy em Massa bem-sucedido
                    elif log_data.get("deploy_type") == "mass":
                        resultados = log_data.get("results", {}).get("resultados", [])
                        for res in resultados:
                            bases = res.get("bases", {})
                            # Avalia cada banco (EX: XML, GERENCIAL, FISCAL)
                            for base_nome, base_result in bases.items():
                                if base_result.get("status") == "error":
                                    # Empacota num dicionário mais limpo pra mandar pra IA
                                    error_logs.append({
                                        "token": res.get("token"),
                                        "banco": base_nome,
                                        "detalhes": base_result
                                    })
                                    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Falha ao ler cache de histórico: {str(e)}")
        
    if not error_logs:
        return {"status": "success", "message": "Nenhum erro de deploy encontrado para a data informada. Tudo perfeito!"}
        
    try:
        # Dispara o lote de erros para processamento Mágico via Gemini
        analise_ia = analyze_deploy_logs(error_logs, as_json=as_json)
        return {
            "status": "success", 
            "date": target_date, 
            "format": "json" if as_json else "markdown",
            "analysis": analise_ia
        }
        
    except ValueError as ve:
        # Pega a exceção de chave não encontrada configurada no ai_service
        raise HTTPException(status_code=401, detail=str(ve))
    except Exception as e:
        # Erro bruto de rede ou indisponibilidade da Google
        raise HTTPException(status_code=500, detail=f"Erro na geração pela IA GeminI: {str(e)}")

@router.post("/speech-to-deploy")
async def speech_to_deploy_endpoint(audio: UploadFile = File(...), as_json: bool = False):
    """
    Recebe interativamente um arquivo de áudio nativo (UploadFile binário),
    extrai os bytes e invoca a API do Google Gemini para escutar a voz e
    gerar todo o fluxo de deploy SQL correspondente.
    Passando ?as_json=true (via Query Params) obriga o retorno arquitetural blindado.
    """
    mime_type = audio.content_type
    filename = audio.filename.lower() if audio.filename else ""
    
    # Validação Mágica de Formatos (contorna cURL cru que manda octet-stream e WhatsApp que manda video/ogg)
    if mime_type == "application/octet-stream":
        if filename.endswith(".ogg"):
            mime_type = "audio/ogg"
        elif filename.endswith(".mp3"):
            mime_type = "audio/mp3"
        elif filename.endswith(".wav"):
            mime_type = "audio/wav"
        elif filename.endswith(".m4a"):
            mime_type = "audio/mp4"
            
    # WhatsApp (pelo navegador Web ou APIs) costuma enviar OGG mas o cabeçalho vem como video/ogg
    if not mime_type or not mime_type.startswith("audio/"):
        if mime_type and "ogg" in mime_type or "ogg" in filename:
            mime_type = "audio/ogg" # Recategoriza Forçadamente para evitar 400 do Google Cloud
        elif mime_type and "mp4" in mime_type or "mp4" in filename: # Telegram/Whatsapp Voice note em alguns aparelhos
            mime_type = "audio/mp4"
        else:
            raise HTTPException(status_code=400, detail=f"Formato rejeitado. O arquivo parece ser: {audio.content_type}. Envie apenas áudios.")
            
    try:
        # Sugando os blocos de bytes do áudio pra RAM
        file_bytes = await audio.read()
        
        # Chama a função super escalável que manda o array pra nuvem e volta o formato exigido
        resultado_ia = generate_sql_from_audio(file_bytes, mime_type, as_json)
        
        # Auditoria de Segurança Bruta: Grava logs físicos de intenções destrutivas na pasta 'history_danger_commands'
        if as_json and isinstance(resultado_ia, dict) and resultado_ia.get("perigoso") is True:
            from lib.logger import save_dangerous_ai_command
            save_dangerous_ai_command(
                transcription=resultado_ia.get("transcricao_real", "Não gravada"),
                sql_generated=resultado_ia.get("sql_gerado", "N/A"),
                intention=resultado_ia.get("intencao_identificada", "N/A")
            )
        elif not as_json and isinstance(resultado_ia, str) and "DESTRUTIVA" in resultado_ia:
            from lib.logger import save_dangerous_ai_command
            save_dangerous_ai_command(
                transcription="(Modo Chat) Ocultado sob Máscara Markdown",
                sql_generated="(Modo Chat) Ocultado sob Máscara Markdown",
                intention=resultado_ia
            )
        
        return {
            "status": "success",
            "message": "Áudio processado e arquitetura SQL gerada com sucesso.",
            "format": "json" if as_json else "markdown",
            "data": resultado_ia
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro de inteligência/processamento sonoro: {str(e)}")
