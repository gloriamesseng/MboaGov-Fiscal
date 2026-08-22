# app/core/events.py
from typing import Callable
import joblib
from fastapi import FastAPI
from loguru import logger
from sqlalchemy.exc import OperationalError
from core.config import MEMOIZATION_FLAG
from db.db_sync import engine
from db.base import Base

def preload_model():
    """
    Initialisation et mise en mémoire des composants IA au démarrage du serveur
    """
    try:
        from services.llm_handler import LlamaModelHandler
        LlamaModelHandler.verify_and_preload(model_name="Llama-3.3-70B-Instruct")
    except Exception as e:
        logger.error(f"Échec de l'initialisation du handler Llama: {str(e)}")


def create_start_app_handler(app: FastAPI) -> Callable:
    def start_app() -> None:
        # Si le drapeau est actif, on précharge toutes nos briques d'intelligence
        if MEMOIZATION_FLAG:
            preload_model()
            
        # Initialisation de la base de données locale
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Base de données locale initialisée avec succès.")
        except OperationalError:
            logger.exception("Échec critique lors de l'initialisation de la base de données")

    return start_app