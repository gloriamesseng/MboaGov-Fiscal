import asyncio
from core.logging import LoggingService
import ollama
from core.settings import settings
logger= LoggingService.get_logger(
    file_name="llm_handler.log"
)


def get_client():
    return ollama.AsyncClient(host=settings.OLLAMA_BASE_URL)


class LlamaModelHandler:
    _model_ready: bool = False
    _model_loading: bool = False
    _lock = asyncio.Lock()

    @classmethod
    def get_state(cls):
        return {
            "model_ready": cls._model_ready,
            "active_model": settings.OLLAMA_MODEL,
            "loading": cls._model_loading,
        }

    @classmethod
    async def verify_model_available(cls) -> bool:
        async with cls._lock:
            try:
                client = get_client()

                logger.info(f"Checking if model '{settings.OLLAMA_MODEL}' is installed")

                models = await client.list()
            
                # DEBUG IMPORTANT
                logger.info(f"RAW OLLAMA LIST RESPONSE: {models}")

                models_list = [
                    model.get("name") or model.get("model")
                    for model in models.get("models", [])
                ]

                logger.info(f"Installed models: {models_list}")

                is_available = settings.OLLAMA_MODEL in models_list

                logger.info(f"Model '{settings.OLLAMA_MODEL}' available: {is_available}")

                cls._model_ready = is_available

                return is_available

            except Exception as e:
                logger.exception(f"Failed to check model availability: {str(e)}")

                cls._model_ready = False
                return False

    @classmethod
    async def ensure_model(cls):
        if cls._model_ready:
            return

        cls._model_loading = True

        try:
            available = await cls.verify_model_available()

            if available:
                logger.info(f"Model already installed: {settings.OLLAMA_MODEL}")
                cls._model_ready = True
                return

            client = await cls.wait_for_ollama()

            logger.warning(f"Pulling EXACT model from settings: {settings.OLLAMA_MODEL}",)

            await client.pull(settings.OLLAMA_MODEL)

            cls._model_ready = True

            logger.info(f"Model successfully downloaded: {settings.OLLAMA_MODEL}")

        except Exception as e:
            logger.exception(f"Model initialization failed: {str(e)}")
            cls._model_ready = False
            raise

        finally:
            cls._model_loading = False

    @classmethod
    async def wait_for_ollama(cls):
        client = get_client()

        delay = 1

        while True:
            try:
                await client.list()

                logger.info("Ollama is ready")

                return client

            except Exception as e:
                logger.warning(f"Ollama not ready yet ({str(e)}), retry in {delay}s...")

                await asyncio.sleep(delay)

                delay = min(delay * 2, 10)