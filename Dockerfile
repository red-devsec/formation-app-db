# ─────────────────────────────────────────────
#  Étape 1 : Build (installation des dépendances)
# ─────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /build

# Copier uniquement les dépendances d'abord (cache Docker optimisé)
COPY app/requirements.txt .

RUN pip install --upgrade pip && \
    pip install --prefix=/install --no-cache-dir -r requirements.txt

# ─────────────────────────────────────────────
#  Étape 2 : Image finale (légère)
# ─────────────────────────────────────────────
FROM python:3.12-slim

# Métadonnées
LABEL maintainer="FormaTech DevOps Team"
LABEL version="1.0.0"
LABEL description="Application web de catalogue de formations"

# Installation de curl pour healthcheck
RUN apt-get update && \
    apt-get install -y curl && \
    rm -rf /var/lib/apt/lists/*

# Utilisateur non-root pour la sécurité
RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

# Copier les librairies installées depuis le builder
COPY --from=builder /install /usr/local

# Copier le code source
COPY app/ .

# Définir les droits
RUN chown -R appuser:appuser /app
USER appuser

# Port exposé
EXPOSE 5000

# Variables d'environnement
ENV FLASK_ENV=production
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Health check intégré (avec curl)
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Lancement via Gunicorn (serveur WSGI de production)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "app:app"]