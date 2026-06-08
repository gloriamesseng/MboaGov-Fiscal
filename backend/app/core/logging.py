from pathlib import Path
from loguru import logger


class LoggingService:
    """
    Système de logging exclusif par fichier via Loguru.
    Aucune sortie console, aucun mélange de données.
    """

    LOG_DIR = Path("logs")
    _initialized: bool = False
    _registered_files = set()

    @classmethod
    def init(cls):
        """
        Initialise le système global une seule fois.
        """
        if cls._initialized:
            return

        cls.LOG_DIR.mkdir(parents=True, exist_ok=True)

        # Supprime TOUS les sinks par défaut (Console, etc.)
        logger.remove()
        cls._initialized = True

    @classmethod
    def get_logger(cls, file_name: str):
        """
        Configure un canal exclusif pour un fichier de log.
        """
        if not cls._initialized:
            cls.init()

        # Évite d'ajouter plusieurs fois le même sink si get_logger est réappelé
        if file_name not in cls._registered_files:
            log_path = cls.LOG_DIR / file_name
            def make_filter(target):
                return lambda record: record["extra"].get("log_target") == target

            # Ajout du fichier avec son filtre exclusif
            logger.add(
                sink=str(log_path),
                level="DEBUG",
                rotation="10 MB",
                retention="7 days",
                encoding="utf-8",
                backtrace=True,
                diagnose=True,
                filter=make_filter(file_name), # C'est la clé anti-mélange
                format=(
                    "{time:YYYY-MM-DD HH:mm:ss} | "
                    "{level} | "
                    "{name}:{function}:{line} | "
                    "{message}"
                ),
            )
            cls._registered_files.add(file_name)
        return logger.bind(log_target=file_name)