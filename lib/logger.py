import os
import json
import shutil
from datetime import datetime

# Sobe um nível para que a pasta history continue na raiz do projeto (fora de lib/)
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
history_dir = os.path.join(base_dir, 'history')

def cleanup_old_logs(days=30):
    """
    Varre a pasta history e empacota (.zip) subpastas mais antigas que 'days'.
    Após empacotar com sucesso o log, exclui a pasta explícita gigante.
    """
    if not os.path.exists(history_dir):
        return
        
    now = datetime.now()
    for item in os.listdir(history_dir):
        item_path = os.path.join(history_dir, item)
        if os.path.isdir(item_path):
            try:
                # Parsing da flag da folder que é obrigatoriamente a data (YYYY-MM-DD)
                folder_date = datetime.strptime(item, '%Y-%m-%d')
                if (now - folder_date).days > days:
                    zip_path = os.path.join(history_dir, f"{item}")
                    
                    if not os.path.exists(f"{zip_path}.zip"):
                        shutil.make_archive(zip_path, 'zip', item_path)
                        print(f"[Garbage Collector] Histórico {item} zipado perfeitamente.")
                        
                    # Deleta a root pesada json apenas se confirmou que o zip foi alocado validamente
                    if os.path.exists(f"{zip_path}.zip") and os.path.getsize(f"{zip_path}.zip") > 0:
                        shutil.rmtree(item_path)
            except ValueError:
                continue # ignora subpastas sem o padrão de formato de data


def save_deploy_history(deploy_type, payload, results):
    """
    Salva o histórico do deploy em um arquivo JSON.
    deploy_type: 'individual' ou 'mass'
    payload: o json enviado na requisição original
    results: os resultados / status processados
    """
    now = datetime.now()
    date_str = now.strftime('%Y-%m-%d')
    time_str = now.strftime('%Hh%Mm%Ss')

    day_dir = os.path.join(history_dir, date_str)
    
    # Cria a pasta do dia dentro de history/ caso não exista
    if not os.path.exists(day_dir):
        try:
            os.makedirs(day_dir)
        except Exception as e:
            print(f"Aviso: Não foi possível criar diretório de histórico {day_dir}: {e}")
            return

    # Adiciona o token no nome do arquivo se for individual para facilitar o rastreio visual
    token_suffix = ""
    if deploy_type == 'individual' and payload.get('token'):
        token_suffix = f"_{payload.get('token')}"

    filename = f"{time_str}_deploy_{deploy_type}{token_suffix}.json"
    filepath = os.path.join(day_dir, filename)

    # Estrutura unificada que será escrita para auditoria
    log_data = {
        "timestamp": now.isoformat(),
        "deploy_type": deploy_type,
        "request_payload": payload,
        "results": results
    }

    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, ensure_ascii=False, indent=2)
        print(f"Log de deploy salvo com sucesso em: {filepath}")
    except Exception as e:
        print(f"Aviso: Falha ao salvar log em {filepath}: {e}")

def save_dangerous_ai_command(transcription: str, sql_generated: str, intention: str):
    """
    Grava um log de auditoria físico sempre que a IA constatar um comando destrutivo (DROP, DELETE, etc).
    """
    now = datetime.now()
    date_str = now.strftime('%Y-%m-%d')
    time_str = now.strftime('%Hh%Mm%Ss')
    
    danger_dir = os.path.join(base_dir, 'history_danger_commands', date_str)
    
    if not os.path.exists(danger_dir):
        try:
            os.makedirs(danger_dir)
        except Exception as e:
            print(f"Aviso: Não foi possível criar diretório de histórico de perigo {danger_dir}: {e}")
            return
            
    log_name = f"{time_str}_DANGER_SPEECH.json"
    log_path = os.path.join(danger_dir, log_name)
    
    payload = {
        "timestamp": now.isoformat(),
        "transcricao_real": transcription,
        "intencao_identificada": intention,
        "sql_gerado": sql_generated,
        "nivel_ameaca": "CRITICO - Intervenção da IA"
    }
    
    try:
        with open(log_path, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print(f"🚨 ALERTA GATILHADO: Comando perigoso salvo em cofre de auditoria: {log_path}")
    except Exception as e:
        print(f"Aviso: Falha ao salvar log GATILHO em {log_path}: {e}")
