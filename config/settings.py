"""
Configuration centralisée de l'application NutriScan.

Ce module charge les variables d'environnement et expose
une instance Settings pour toute l'application.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

# Charger les variables d'environnement depuis .env
load_dotenv()

# Chemin racine du projet
ROOT_DIR = Path(__file__).parent.parent


class Settings(BaseSettings):
    """Configuration de l'application NutriScan."""

    # ==========================================
    # Clés API
    # ==========================================
    # Ollama (local)
    ollama_api_base: str = Field(
        default="http://localhost:11434",
        alias="OLLAMA_API_BASE",
        description="URL de base Ollama"
    )

    # Mistral Cloud (optionnel)
    mistral_api_key: Optional[str] = Field(
        default=None,
        alias="MISTRAL_API_KEY",
        description="Clé API Mistral AI"
    )

    # Azure OpenAI (optionnel)
    azure_api_key: Optional[str] = Field(
        default=None,
        alias="AZURE_API_KEY",
        description="Clé API Azure OpenAI"
    )
    azure_api_base: Optional[str] = Field(
        default=None,
        alias="AZURE_API_BASE",
        description="URL de base Azure OpenAI"
    )
    azure_api_version: str = Field(
        default="2024-02-15-preview",
        alias="AZURE_API_VERSION"
    )
    azure_phi_deployment: str = Field(
        default="phi-3-mini",
        alias="AZURE_PHI_DEPLOYMENT"
    )

    # ==========================================
    # Configuration des modèles IA
    # ==========================================
    default_model: str = Field(
        default="ollama/mistral",
        alias="DEFAULT_MODEL",
        description="Modèle principal pour les analyses"
    )
    fallback_model: str = Field(
        default="ollama/phi3",
        alias="FALLBACK_MODEL",
        description="Modèle de secours"
    )

    # ==========================================
    # OpenFoodFacts
    # ==========================================
    openfoodfacts_api_url: str = Field(
        default="https://world.openfoodfacts.org/api/v2",
        alias="OPENFOODFACTS_API_URL"
    )
    openfoodfacts_user_agent: str = Field(
        default="NutriScan/1.0 (contact@nutriscan.app)",
        alias="OPENFOODFACTS_USER_AGENT"
    )

    # ==========================================
    # Cache
    # ==========================================
    cache_expiry_hours: int = Field(
        default=48,
        alias="CACHE_EXPIRY_HOURS",
        description="Durée de validité du cache en heures"
    )
    cache_dir: str = Field(
        default=".cache",
        alias="CACHE_DIR"
    )

    # ==========================================
    # Application
    # ==========================================
    debug: bool = Field(
        default=False,
        alias="DEBUG"
    )
    max_search_results: int = Field(
        default=20,
        alias="MAX_SEARCH_RESULTS"
    )
    max_comparison_products: int = Field(
        default=4,
        alias="MAX_COMPARISON_PRODUCTS"
    )

    # ==========================================
    # Constantes nutritionnelles (ANSES)
    # ==========================================
    # Seuils pour 100g
    NUTRITION_THRESHOLDS: dict = {
        "sugar": {"low": 5, "medium": 12.5, "high": 22.5},
        "salt": {"low": 0.3, "medium": 1.5, "high": 2.3},
        "fat": {"low": 3, "medium": 17.5, "high": 21},
        "saturated_fat": {"low": 1.5, "medium": 5, "high": 6},
        "fiber": {"low": 3, "medium": 6, "high": 8},
        "protein": {"low": 5, "medium": 10, "high": 20},
    }

    # Apports journaliers recommandés (adulte)
    DAILY_VALUES: dict = {
        "energy_kcal": 2000,
        "fat": 70,
        "saturated_fat": 20,
        "carbohydrates": 260,
        "sugars": 50,
        "fiber": 30,
        "proteins": 50,
        "salt": 6,
        "sodium": 2.4,
    }

    # Couleurs Nutri-Score officielles
    NUTRISCORE_COLORS: dict = {
        "a": "#038141",
        "b": "#85BB2F",
        "c": "#FECB02",
        "d": "#EE8100",
        "e": "#E63E11",
        "unknown": "#808080",
    }

    # Couleurs NOVA
    NOVA_COLORS: dict = {
        1: "#038141",
        2: "#85BB2F",
        3: "#EE8100",
        4: "#E63E11",
        0: "#808080",
    }

    class Config:
        """Configuration Pydantic."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    @property
    def cache_path(self) -> Path:
        """Retourne le chemin absolu du cache."""
        return ROOT_DIR / self.cache_dir

    def is_mistral_configured(self) -> bool:
        """Vérifie si Mistral est configuré."""
        return bool(self.mistral_api_key)

    def is_azure_configured(self) -> bool:
        """Vérifie si Azure est configuré."""
        return bool(self.azure_api_key and self.azure_api_base)

    def is_ollama_configured(self) -> bool:
        """Vérifie si Ollama est configuré (modèle ollama/)."""
        return self.default_model.startswith("ollama/") or self.fallback_model.startswith("ollama/")

    def is_ai_available(self) -> bool:
        """Vérifie si au moins un modèle IA est disponible."""
        return self.is_ollama_configured() or self.is_mistral_configured() or self.is_azure_configured()


# Instance singleton accessible dans toute l'application
settings = Settings()
