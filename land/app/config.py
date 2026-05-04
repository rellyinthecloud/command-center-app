"""Land Intelligence — Configuration and model fallback."""

import os
from typing import Optional


def get_model_config():
    """Get model configuration with fallback chain:
    1. Vertex AI (GCP) — preferred
    2. Gemini API key — direct
    3. Ollama local — fallback
    """
    from google.adk.models import Gemini, LiteLlm

    # Check for Vertex AI
    project = os.environ.get("GOOGLE_CLOUD_PROJECT")
    use_vertex = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "false").lower() == "true"
    
    if project and use_vertex:
        try:
            import google.auth
            credentials, _ = google.auth.default()
            if credentials.valid:
                return Gemini(
                    model="gemini-2.5-pro-latest",
                    retry_options={"attempts": 3},
                )
        except Exception:
            pass

    # Check for Gemini API key
    api_key = os.environ.get("GOOGLE_API_KEY")
    if api_key:
        os.environ["GOOGLE_API_KEY"] = api_key
        return Gemini(
            model="gemini-2.5-pro-latest",
            retry_options={"attempts": 3},
        )

    # Fallback to Ollama local
    ollama_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model = os.environ.get("OLLAMA_MODEL", "gemma3:4b")
    
    return LiteLlm(
        model=f"ollama/{ollama_model}",
        base_url=ollama_url,
    )


def get_flash_model():
    """Get lightweight model for fast agents."""
    from google.adk.models import Gemini, LiteLlm

    project = os.environ.get("GOOGLE_CLOUD_PROJECT")
    use_vertex = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "false").lower() == "true"
    
    if project and use_vertex:
        try:
            import google.auth
            credentials, _ = google.auth.default()
            if credentials.valid:
                return Gemini(model="gemini-flash-latest", retry_options={"attempts": 3})
        except Exception:
            pass

    api_key = os.environ.get("GOOGLE_API_KEY")
    if api_key:
        return Gemini(model="gemini-flash-latest", retry_options={"attempts": 3})

    ollama_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model = os.environ.get("OLLAMA_MODEL", "gemma3:4b")
    return LiteLlm(model=f"ollama/{ollama_model}", base_url=ollama_url)


class Config:
    """Application configuration."""

    MIN_PROFIT_SCORE = float(os.environ.get("MIN_PROFIT_SCORE_THRESHOLD", 65))
    RISK_TOLERANCE = os.environ.get("RISK_TOLERANCE", "medium")
    MAX_BUDGET = float(os.environ.get("MAX_INVESTMENT_BUDGET", 2000))
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")


CONFIG = Config()
