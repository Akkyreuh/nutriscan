"""
Validateurs pour les données NutriScan.

Validation des codes-barres, entrées utilisateur, et données produits.
"""

import re
from typing import Optional, Tuple


class Validators:
    """Collection de validateurs pour NutriScan."""

    @staticmethod
    def validate_barcode(barcode: str) -> Tuple[bool, Optional[str]]:
        """
        Valide un code-barres EAN-13 ou EAN-8.

        Args:
            barcode: Code-barres à valider.

        Returns:
            Tuple (is_valid, error_message).
        """
        if not barcode:
            return False, "Le code-barres est vide"

        # Nettoyer le code-barres
        cleaned = barcode.strip().replace(" ", "").replace("-", "")

        # Vérifier que c'est numérique
        if not cleaned.isdigit():
            return False, "Le code-barres doit contenir uniquement des chiffres"

        # Vérifier la longueur (EAN-8 ou EAN-13)
        if len(cleaned) not in [8, 13]:
            return False, "Le code-barres doit avoir 8 ou 13 chiffres"

        # Vérifier le checksum (digit de contrôle)
        if not Validators._verify_ean_checksum(cleaned):
            return False, "Le code-barres a un chiffre de contrôle invalide"

        return True, None

    @staticmethod
    def _verify_ean_checksum(barcode: str) -> bool:
        """
        Vérifie le checksum EAN.

        Args:
            barcode: Code-barres nettoyé.

        Returns:
            True si le checksum est valide.
        """
        try:
            digits = [int(d) for d in barcode]
            
            if len(barcode) == 13:
                # EAN-13
                odd_sum = sum(digits[0::2])
                even_sum = sum(digits[1::2])
                checksum = (10 - ((odd_sum + even_sum * 3) % 10)) % 10
                return checksum == digits[-1]
            elif len(barcode) == 8:
                # EAN-8
                odd_sum = sum(digits[0::2])
                even_sum = sum(digits[1::2])
                checksum = (10 - ((odd_sum * 3 + even_sum) % 10)) % 10
                return checksum == digits[-1]
            
            return False
        except (ValueError, IndexError):
            return False

    @staticmethod
    def validate_search_query(query: str) -> Tuple[bool, Optional[str]]:
        """
        Valide une requête de recherche.

        Args:
            query: Requête à valider.

        Returns:
            Tuple (is_valid, error_message).
        """
        if not query:
            return False, "La recherche est vide"

        cleaned = query.strip()

        if len(cleaned) < 2:
            return False, "La recherche doit contenir au moins 2 caractères"

        if len(cleaned) > 100:
            return False, "La recherche est trop longue (max 100 caractères)"

        # Vérifier les caractères dangereux
        dangerous_patterns = [
            r'<script',
            r'javascript:',
            r'on\w+\s*=',
        ]
        for pattern in dangerous_patterns:
            if re.search(pattern, cleaned, re.IGNORECASE):
                return False, "La recherche contient des caractères non autorisés"

        return True, None

    @staticmethod
    def validate_nutrient_value(
        value: float,
        nutrient: str,
        max_value: float = 100
    ) -> Tuple[bool, Optional[str]]:
        """
        Valide une valeur nutritionnelle.

        Args:
            value: Valeur à valider.
            nutrient: Nom du nutriment.
            max_value: Valeur maximale autorisée.

        Returns:
            Tuple (is_valid, error_message).
        """
        if value < 0:
            return False, f"{nutrient} ne peut pas être négatif"

        if value > max_value:
            return False, f"{nutrient} semble trop élevé (max {max_value}g)"

        return True, None

    @staticmethod
    def validate_nutriscore(grade: str) -> bool:
        """
        Valide un grade Nutri-Score.

        Args:
            grade: Grade à valider.

        Returns:
            True si valide.
        """
        valid_grades = ["a", "b", "c", "d", "e", "unknown"]
        return grade.lower() in valid_grades

    @staticmethod
    def validate_nova_group(nova: int) -> bool:
        """
        Valide un groupe NOVA.

        Args:
            nova: Groupe à valider.

        Returns:
            True si valide.
        """
        return nova in [0, 1, 2, 3, 4]

    @staticmethod
    def sanitize_input(text: str, max_length: int = 500) -> str:
        """
        Nettoie une entrée utilisateur.

        Args:
            text: Texte à nettoyer.
            max_length: Longueur maximale.

        Returns:
            Texte nettoyé.
        """
        if not text:
            return ""

        # Supprimer les espaces en trop
        cleaned = " ".join(text.split())

        # Limiter la longueur
        if len(cleaned) > max_length:
            cleaned = cleaned[:max_length]

        # Échapper les caractères HTML basiques
        cleaned = cleaned.replace("<", "&lt;").replace(">", "&gt;")

        return cleaned

    @staticmethod
    def is_valid_url(url: str) -> bool:
        """
        Vérifie si une URL est valide.

        Args:
            url: URL à vérifier.

        Returns:
            True si l'URL est valide.
        """
        if not url:
            return False

        url_pattern = re.compile(
            r'^https?://'  # http:// ou https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domaine
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
            r'(?::\d+)?'  # port optionnel
            r'(?:/?|[/?]\S+)$', re.IGNORECASE
        )

        return bool(url_pattern.match(url))

    @staticmethod
    def validate_diet_type(diet: str) -> Tuple[bool, Optional[str]]:
        """
        Valide un type de régime alimentaire.

        Args:
            diet: Type de régime.

        Returns:
            Tuple (is_valid, error_message).
        """
        valid_diets = [
            "végétarien",
            "végétalien",
            "vegan",
            "sans gluten",
            "sans lactose",
            "halal",
            "casher",
            "sans porc",
            "pescétarien",
            "flexitarien",
        ]

        cleaned = diet.lower().strip()

        # Vérification exacte ou partielle
        for valid_diet in valid_diets:
            if cleaned == valid_diet or valid_diet in cleaned:
                return True, None

        return False, f"Régime non reconnu. Essayez: {', '.join(valid_diets[:5])}"
