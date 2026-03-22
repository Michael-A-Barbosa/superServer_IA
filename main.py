from fastapi import FastAPI
from contextlib import asynccontextmanager
import uvicorn

from api.controllerDeploy import router as deploy_router
from api.controllerAI import router as ai_router
from lib.logger import cleanup_old_logs

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Executa na inicialização (Startup)
    print("Acionando Garbage Collector do History (Compactando pastas > 30 dias para .zip)...")
    cleanup_old_logs(days=30)
    print("Iniciando easyTechDeployer nas instâncias de desenvolvimento...")
    print("Documentação interativa Swagger disponível em: http://localhost:5050/docs")
    yield
    # Limpeza/Desligamento (Shutdown)
    print("Desligando easyTechDeployer...")

app = FastAPI(
    title="EasyTech Deployer API",
    description="API robusta para execução remota em massa de scripts Firebird",
    version="2.0.0",
    lifespan=lifespan
)

# Registrando o controller/roteador de Deploy
app.include_router(deploy_router)
app.include_router(ai_router)

@app.get("/", tags=["Healthcheck"])
def root():
    return {"mensagem": "easyTechDeployer FastAPI está online!"}

if __name__ == '__main__':
    # Executa o servidor interno na porta desejada
    uvicorn.run("main:app", host="0.0.0.0", port=5050, reload=True)
