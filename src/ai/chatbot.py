"""
Chatbot conversationnel pour les questions nutrition.

Utilise Phi-3 (fallback) pour des réponses rapides et légères.
"""

from typing import Optional, List, Dict
from dataclasses import dataclass, field

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings
from .llm_client import llm_client, LLMResponse
from .prompts import Prompts


@dataclass
class ChatMessage:
    """
    Message de chat.

    Attributes:
        role: Rôle (user ou assistant).
        content: Contenu du message.
    """
    role: str
    content: str


@dataclass
class ChatSession:
    """
    Session de chat avec historique.

    Attributes:
        messages: Liste des messages.
        context: Contexte optionnel (produit en cours).
    """
    messages: List[ChatMessage] = field(default_factory=list)
    context: Optional[str] = None

    def add_message(self, role: str, content: str) -> None:
        """
        Ajoute un message à l'historique.

        Args:
            role: Rôle du message.
            content: Contenu du message.
        """
        self.messages.append(ChatMessage(role=role, content=content))

        # Limiter l'historique
        max_messages = settings.max_search_results * 2  # Environ 40 messages
        if len(self.messages) > max_messages:
            self.messages = self.messages[-max_messages:]

    def get_messages_for_api(self) -> List[Dict[str, str]]:
        """
        Convertit les messages pour l'API LLM.

        Returns:
            Liste de dictionnaires pour l'API.
        """
        api_messages = [
            {
                "role": "system",
                "content": Prompts.format_chatbot_system(self.context or "Aucun")
            }
        ]

        for msg in self.messages:
            api_messages.append({
                "role": msg.role,
                "content": msg.content
            })

        return api_messages

    def clear(self) -> None:
        """Efface l'historique."""
        self.messages = []
        self.context = None


class NutritionChatbot:
    """
    Chatbot spécialisé en nutrition.

    Gère les sessions de chat et utilise Phi-3 pour les réponses.
    """

    def __init__(self):
        """Initialise le chatbot."""
        self.sessions: Dict[str, ChatSession] = {}

    def get_session(self, session_id: str = "default") -> ChatSession:
        """
        Récupère ou crée une session.

        Args:
            session_id: Identifiant de session.

        Returns:
            Session de chat.
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = ChatSession()
        return self.sessions[session_id]

    def set_context(self, session_id: str, context: str) -> None:
        """
        Définit le contexte de la session (produit en cours).

        Args:
            session_id: Identifiant de session.
            context: Contexte à définir.
        """
        session = self.get_session(session_id)
        session.context = context

    def chat(
        self,
        message: str,
        session_id: str = "default"
    ) -> str:
        """
        Envoie un message et reçoit une réponse.

        Args:
            message: Message de l'utilisateur.
            session_id: Identifiant de session.

        Returns:
            Réponse du chatbot.
        """
        session = self.get_session(session_id)

        # Ajouter le message utilisateur
        session.add_message("user", message)

        # Préparer les messages pour l'API
        api_messages = session.get_messages_for_api()

        # Générer la réponse (utiliser phi3 pour le chatbot - plus rapide)
        response = llm_client.chat_with_history(
            messages=api_messages,
            use_fallback=True,  # Phi-3 pour le chatbot
            temperature=0.7,
            max_tokens=300
        )

        if response.success:
            # Ajouter la réponse à l'historique
            session.add_message("assistant", response.content)
            return response.content
        else:
            error_msg = "Désolé, je n'ai pas pu traiter votre question. Veuillez réessayer."
            if settings.debug:
                error_msg += f"\n\nErreur: {response.error}"
            return error_msg

    def explain_ingredient(
        self,
        ingredient: str,
        code: str = "",
        session_id: str = "default"
    ) -> str:
        """
        Explique un ingrédient ou additif.

        Args:
            ingredient: Nom de l'ingrédient.
            code: Code additif (ex: E330).
            session_id: Identifiant de session.

        Returns:
            Explication de l'ingrédient.
        """
        prompt = Prompts.format_ingredient_explain(ingredient, code)
        return self.chat(prompt, session_id)

    def check_dietary_compatibility(
        self,
        diet: str,
        product_name: str,
        session_id: str = "default"
    ) -> str:
        """
        Vérifie la compatibilité avec un régime alimentaire.

        Args:
            diet: Type de régime.
            product_name: Nom du produit.
            session_id: Identifiant de session.

        Returns:
            Résultat de la vérification.
        """
        prompt = Prompts.format_dietary_check(diet, product_name)
        return self.chat(prompt, session_id)

    def get_suggestions(self, session_id: str = "default") -> List[str]:
        """
        Génère des suggestions de questions.

        Args:
            session_id: Identifiant de session.

        Returns:
            Liste de suggestions.
        """
        session = self.get_session(session_id)

        # Suggestions par défaut
        default_suggestions = [
            "Quels sont les bienfaits des fibres ?",
            "Comment réduire ma consommation de sucre ?",
            "Qu'est-ce que le Nutri-Score ?",
            "Les additifs sont-ils dangereux ?",
            "Combien de sel par jour maximum ?",
        ]

        # Suggestions contextuelles si un produit est en cours
        if session.context:
            contextual = [
                "Explique-moi les ingrédients de ce produit",
                "Ce produit est-il adapté aux enfants ?",
                "Puis-je consommer ce produit tous les jours ?",
                "Quelles alternatives plus saines ?",
            ]
            return contextual[:3] + default_suggestions[:2]

        return default_suggestions

    def reset_session(self, session_id: str = "default") -> None:
        """
        Réinitialise une session.

        Args:
            session_id: Identifiant de session.
        """
        if session_id in self.sessions:
            self.sessions[session_id].clear()

    def get_history(self, session_id: str = "default") -> List[Dict[str, str]]:
        """
        Récupère l'historique de la session.

        Args:
            session_id: Identifiant de session.

        Returns:
            Liste de messages.
        """
        session = self.get_session(session_id)
        return [
            {"role": msg.role, "content": msg.content}
            for msg in session.messages
        ]


# Instance singleton
chatbot = NutritionChatbot()
