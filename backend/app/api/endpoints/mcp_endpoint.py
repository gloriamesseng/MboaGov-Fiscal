from services.llm_handler import LlamaModelHandler
import ollama
from fastapi import HTTPException
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from db.db_sync import get_db
from schemas.taxpayer import TaxpayerRequest
from services.taxpayer.taxpayer_service import TaxpayerService
from services.tax_service import TaxService

async def chat(prompt: str):
    client = ollama.AsyncClient()
    model = await LlamaModelHandler.ensure_model()
    response = await client.generate(
        model=model,
        prompt=prompt,
    )
    return {
        "model": model,
        "response": response.get("response"),}


async def llm_health():
    state = LlamaModelHandler.get_state()

    if not state["model_ready"]:
        return {
            "status": "warming_up",
            "model_ready": False,
            "active_model": state["active_model"]
        }

    return {
        "status": "ok",
        "model_ready": True,
        "active_model": state["active_model"]
    }
    

def list_tools():
    return {
        "tools": [
            "verify_taxpayer",
            "get_tax_obligations"
        ]
    }

async def verify_taxpayer(payload: TaxpayerRequest, db: Session = Depends(get_db)):

    result = await TaxpayerService.verify_taxpayer(db, payload.niu)

    return {
        "niu": result.niu,
        "legal_name": result.legal_name,
        "tax_center": result.tax_center,
        "status": result.status,
    }


def get_tax_obligations(payload: TaxpayerRequest, db: Session = Depends(get_db)):

    obligations = TaxService.get_tax_obligations(db, payload.niu)

    return {
        "niu": payload.niu,
        "obligations": [
            {
                "tax_type": o.tax_type,
                "status": o.status,
                "amount": o.amount,
                "period": o.period,
            }
            for o in obligations
        ],
    }