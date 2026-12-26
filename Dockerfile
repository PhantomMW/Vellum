FROM python:3.11-slim

LABEL org.opencontainers.image.source="https://github.com/PhantomMW/vellum"
LABEL org.opencontainers.image.title="Vellum — Executive Career & ATS Intelligence Studio"
LABEL org.opencontainers.image.description="Private 8-workspace ATS calibration, live Keyword X-Ray, What-If Score Simulator, deterministic zero-fabrication guardrails, and Arabic/English RTL PDF career kits."
LABEL org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

WORKDIR /app

# Create non-root user
RUN adduser --disabled-password --gecos "" vellum

# Install dependencies first for optimal layer caching
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy application source
COPY --chown=vellum:vellum . .

USER vellum

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)" || exit 1

ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
