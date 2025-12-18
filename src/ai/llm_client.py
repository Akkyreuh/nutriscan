"""
Client LiteLLM pour l'interaction avec les modèles IA.

Supporte Ollama (local), Mistral et Phi-3 avec fallback automatique.
"""

import os
from typing import Optional, List, Dict, Generator
from dataclasses import dataclass

from litellm import completion

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings


@dataclass
class LLMResponse:
    """
    Réponse d'un modèle LLM.

    Attributes:
        content: Contenu de la réponse.
        model: Modèle utilisé.
        tokens_used: Nombre de tokens utilisés.
        success: True si la requête a réussi.
        error: Message d'erreur si échec.
    """
    content: str
    model: str
    tokens_used: int = 0
    success: bool = True
    error: Optional[str] = None


class LLMClient:
    """
    Client wrapper pour LiteLLM supportant Mistral et Phi-3.

    Gère automatiquement le fallback entre les modèles et la configuration
    des clés API.
    """

    def __init__(self):
        """Initialise le client avec les clés API depuis les settings."""
        self.default_model = settings.default_model
        self.fallback_model = settings.fallback_model
        self._configure_api_keys()

    def _configure_api_keys(self) -> None:
        """Configure les clés API dans l'environnement pour LiteLLM."""
        # Ollama (local)
        if settings.ollama_api_base:
            os.environ["OLLAMA_API_BASE"] = settings.ollama_api_base

        # Mistral Cloud
        if settings.mistral_api_key:
            os.environ["MISTRAL_API_KEY"] = settings.mistral_api_key

        # Azure OpenAI
        if settings.azure_api_key:
            os.environ["AZURE_API_KEY"] = settings.azure_api_key

        if settings.azure_api_base:
            os.environ["AZURE_API_BASE"] = settings.azure_api_base

        if settings.azure_api_version:
            os.environ["AZURE_API_VERSION"] = settings.azure_api_version

    def chat(
        self,
        prompt: str,
        system: str = "",
        use_fallback: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """
        Envoie un message au modèle et retourne la réponse.

        Args:
            prompt: Message utilisateur.
            system: Prompt système (optionnel).
            use_fallback: Utiliser le modèle de fallback.
            temperature: Température de génération (0-1).
            max_tokens: Nombre maximum de tokens en réponse.

        Returns:
            Contenu de la réponse.

        Raises:
            Exception: Si les deux modèles échouent.
        """
        model = self.fallback_model if use_fallback else self.default_model

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            response = completion(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content

        except Exception as e:
            if settings.debug:
                print(f"Erreur LLM ({model}): {e}")

            # Fallback automatique
            if not use_fallback:
                return self.chat(
                    prompt=prompt,
                    system=system,
                    use_fallback=True,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
            raise e

    def chat_with_history(
        self,
        messages: List[Dict[str, str]],
        use_fallback: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> LLMResponse:
        """
        Envoie une conversation avec historique.

        Args:
            messages: Liste de messages [{"role": "...", "content": "..."}].
            use_fallback: Utiliser le modèle de fallback.
            temperature: Température de génération.
            max_tokens: Tokens maximum.

        Returns:
            LLMResponse avec le contenu et les métadonnées.
        """
        model = self.fallback_model if use_fallback else self.default_model

        try:
            response = completion(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            content = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else 0

            return LLMResponse(
                content=content,
                model=model,
                tokens_used=tokens,
                success=True
            )

        except Exception as e:
            if settings.debug:
                print(f"Erreur LLM ({model}): {e}")

            # Fallback automatique
            if not use_fallback:
                return self.chat_with_history(
                    messages=messages,
                    use_fallback=True,
                    temperature=temperature,
                    max_tokens=max_tokens
                )

            return LLMResponse(
                content="",
                model=model,
                success=False,
                error=str(e)
            )

    def stream_chat(
        self,
        prompt: str,
        system: str = "",
        use_fallback: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> Generator[str, None, None]:
        """
        Génère une réponse en streaming.

        Args:
            prompt: Message utilisateur.
            system: Prompt système.
            use_fallback: Utiliser le fallback.
            temperature: Température.
            max_tokens: Tokens maximum.

        Yields:
            Chunks de texte.
        """
        model = self.fallback_model if use_fallback else self.default_model

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            response = completion(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )

            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            yield f"Erreur: {str(e)}"

    def is_available(self) -> bool:
        """Vérifie si au moins un modèle est disponible."""
        return settings.is_ai_available()

    def get_available_models(self) -> List[str]:
        """Retourne la liste des modèles disponibles."""
        models = []
        if settings.is_ollama_configured():
            if self.default_model.startswith("ollama/"):
                models.append(self.default_model)
            if self.fallback_model.startswith("ollama/"):
                models.append(self.fallback_model)
        if settings.is_mistral_configured():
            models.append("mistral/mistral-large-latest")
        if settings.is_azure_configured():
            models.append("azure/phi-3-mini")
        return models


# Instance singleton
llm_client = LLMClient()
