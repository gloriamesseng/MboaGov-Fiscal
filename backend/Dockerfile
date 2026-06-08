FROM python:3.11.0

ENV PYTHONUNBUFFERED=1
# 💡 Correction 1 : On s'assure que /app est bien dans le chemin de recherche Python
ENV PYTHONPATH="/app:${PYTHONPATH}"

WORKDIR /app

# Copie des fichiers de configuration de dépendances
COPY pyproject.toml ./

# Installation des dépendances avec uv
RUN pip install --upgrade pip && \
    pip install uv && \
    uv pip install --system -e .

ARG DEV=false
RUN if [ "$DEV" = "true" ] ; then uv pip install --system -e .[dev] ; fi

# 💡 Correction 2 : On copie TOUT le code source du projet (pas seulement le sous-dossier app/)
COPY . .

EXPOSE 8080
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]