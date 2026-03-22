import re
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Union

from services.deploy_service import execute_on_bases
from lib.logger import save_deploy_history
from database.db_connect import get_all_clients

router = APIRouter(
    prefix="/deploy",
    tags=["Deploy"]
)

class DeployIndividualRequest(BaseModel):
    token: str
    sqls: Dict[str, Union[str, List[str]]]

class DeployMassRequest(BaseModel):
    sqls: Dict[str, Union[str, List[str]]]

@router.post("/individual")
def deploy_individual(request: DeployIndividualRequest):
    token = request.token
    sqls_dict = request.sqls

    if not sqls_dict:
        raise HTTPException(status_code=400, detail="O parâmetro 'sqls' (como dicionário) não pode estar vazio.")

    try:
        relatorio = execute_on_bases(token, sqls_dict)
        
        response_payload = {
            "status": "completed",
            "token": token,
            "bases": relatorio
        }
        
        # Pydantic v2 compatível
        payload_dict = request.dict() if hasattr(request, 'dict') else request.model_dump()
        save_deploy_history("individual", payload_dict, response_payload)
        
        return response_payload
        
    except Exception as e:
        payload_dict = request.dict() if hasattr(request, 'dict') else request.model_dump()
        err_payload = {"status": "error", "message": f"Erro fatal sistêmico: {str(e)}"}
        save_deploy_history("individual_error", payload_dict, err_payload)
        raise HTTPException(status_code=500, detail=err_payload["message"])


@router.post("/mass")
def deploy_mass(request: DeployMassRequest):
    sqls_dict = request.sqls

    if not sqls_dict:
        raise HTTPException(status_code=400, detail="O parâmetro 'sqls' (como dicionário) não pode estar vazio.")

    clientes = get_all_clients()
    resultados = []

    for token, conf in clientes.items():
        if not isinstance(token, str) or re.match(r'^[A-Fa-f0-9]{32}$', token) is None:
            continue

        if not isinstance(conf, dict) or "Database" not in conf:
            continue

        relatorio_cliente = execute_on_bases(token, sqls_dict)
        
        if relatorio_cliente: 
            resultados.append({
                "token": token,
                "bases": relatorio_cliente
            })

    response_payload = {
        "status": "completed",
        "summary": {
            "total_processados": len(resultados)
        },
        "resultados": resultados
    }
    
    payload_dict = request.dict() if hasattr(request, 'dict') else request.model_dump()
    save_deploy_history("mass", payload_dict, response_payload)
    
    return response_payload
