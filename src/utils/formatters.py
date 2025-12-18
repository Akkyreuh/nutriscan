"""
Formateurs pour l'affichage des données NutriScan.

Formatage des valeurs nutritionnelles, dates, et textes.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any


class Formatters:
    """Collection de formateurs pour NutriScan."""

    @staticmethod
    def format_nutrient(
        value: float,
        unit: str = "g",
        decimals: int = 1
    ) -> str:
        """
        Formate une valeur nutritionnelle.

        Args:
            value: Valeur à formater.
            unit: Unité (g, mg, kcal).
            decimals: Nombre de décimales.

        Returns:
            Valeur formatée.
        """
        if value is None:
            return "N/A"

        if value == 0:
            return f"0 {unit}"

        if value < 0.1 and unit == "g":
            # Convertir en mg si très petit
            return f"{value * 1000:.0f} mg"

        return f"{value:.{decimals}f} {unit}"

    @staticmethod
    def format_percentage(value: float, decimals: int = 0) -> str:
        """
        Formate un pourcentage.

        Args:
            value: Valeur en pourcentage.
            decimals: Nombre de décimales.

        Returns:
            Pourcentage formaté.
        """
        if value is None:
            return "N/A"

        return f"{value:.{decimals}f}%"

    @staticmethod
    def format_nutriscore(grade: str) -> str:
        """
        Formate un Nutri-Score pour l'affichage.

        Args:
            grade: Grade (a-e).

        Returns:
            Grade formaté avec description.
        """
        descriptions = {
            "a": "A - Excellent",
            "b": "B - Bon",
            "c": "C - Moyen",
            "d": "D - Médiocre",
            "e": "E - Mauvais",
            "unknown": "Non disponible",
        }
        return descriptions.get(grade.lower(), "Non disponible")

    @staticmethod
    def format_nova(nova_group: int) -> str:
        """
        Formate un groupe NOVA pour l'affichage.

        Args:
            nova_group: Groupe (1-4).

        Returns:
            Groupe formaté avec description.
        """
        descriptions = {
            1: "1 - Non transformé",
            2: "2 - Ingrédient culinaire",
            3: "3 - Transformé",
            4: "4 - Ultra-transformé",
            0: "Non disponible",
        }
        return descriptions.get(nova_group, "Non disponible")

    @staticmethod
    def format_allergens(allergens: List[str]) -> str:
        """
        Formate une liste d'allergènes.

        Args:
            allergens: Liste des allergènes.

        Returns:
            Chaîne formatée.
        """
        if not allergens:
            return "Aucun allergène déclaré"

        # Capitaliser et joindre
        formatted = [a.capitalize() for a in allergens]
        return ", ".join(formatted)

    @staticmethod
    def format_additives(additives: List[str], limit: int = 5) -> str:
        """
        Formate une liste d'additifs.

        Args:
            additives: Liste des additifs.
            limit: Nombre maximum à afficher.

        Returns:
            Chaîne formatée.
        """
        if not additives:
            return "Aucun additif détecté"

        displayed = additives[:limit]
        remaining = len(additives) - limit

        result = ", ".join(displayed)
        if remaining > 0:
            result += f" (+{remaining} autres)"

        return result

    @staticmethod
    def format_ingredients(
        ingredients_text: str,
        max_length: int = 200
    ) -> str:
        """
        Formate le texte des ingrédients.

        Args:
            ingredients_text: Texte brut.
            max_length: Longueur maximale.

        Returns:
            Texte formaté.
        """
        if not ingredients_text:
            return "Ingrédients non disponibles"

        # Nettoyer
        cleaned = " ".join(ingredients_text.split())

        # Tronquer si nécessaire
        if len(cleaned) > max_length:
            cleaned = cleaned[:max_length].rsplit(" ", 1)[0] + "..."

        return cleaned

    @staticmethod
    def format_product_name(
        name: str,
        brands: str = "",
        max_length: int = 50
    ) -> str:
        """
        Formate le nom d'un produit.

        Args:
            name: Nom du produit.
            brands: Marque(s).
            max_length: Longueur maximale.

        Returns:
            Nom formaté.
        """
        if not name:
            return "Produit inconnu"

        full_name = name
        if brands:
            full_name = f"{name} - {brands}"

        if len(full_name) > max_length:
            full_name = full_name[:max_length-3] + "..."

        return full_name

    @staticmethod
    def format_date(
        date: datetime,
        format_type: str = "short"
    ) -> str:
        """
        Formate une date.

        Args:
            date: Date à formater.
            format_type: Type de format (short, long, relative).

        Returns:
            Date formatée.
        """
        if not date:
            return "N/A"

        if format_type == "short":
            return date.strftime("%d/%m/%Y")
        elif format_type == "long":
            return date.strftime("%d %B %Y à %H:%M")
        elif format_type == "relative":
            now = datetime.now()
            diff = now - date

            if diff.days == 0:
                if diff.seconds < 60:
                    return "À l'instant"
                elif diff.seconds < 3600:
                    minutes = diff.seconds // 60
                    return f"Il y a {minutes} min"
                else:
                    hours = diff.seconds // 3600
                    return f"Il y a {hours}h"
            elif diff.days == 1:
                return "Hier"
            elif diff.days < 7:
                return f"Il y a {diff.days} jours"
            else:
                return date.strftime("%d/%m/%Y")

        return date.isoformat()

    @staticmethod
    def format_number(
        value: float,
        decimals: int = 0,
        thousands_sep: str = " "
    ) -> str:
        """
        Formate un nombre avec séparateur de milliers.

        Args:
            value: Valeur à formater.
            decimals: Nombre de décimales.
            thousands_sep: Séparateur de milliers.

        Returns:
            Nombre formaté.
        """
        if value is None:
            return "N/A"

        formatted = f"{value:,.{decimals}f}"
        # Remplacer le séparateur par défaut
        formatted = formatted.replace(",", thousands_sep)

        return formatted

    @staticmethod
    def format_comparison_table(
        products: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """
        Formate les données pour un tableau de comparaison.

        Args:
            products: Liste de produits avec leurs données.

        Returns:
            Liste formatée pour affichage.
        """
        formatted = []

        for p in products:
            formatted.append({
                "Produit": Formatters.format_product_name(
                    p.get("name", ""),
                    p.get("brands", ""),
                    30
                ),
                "Nutri-Score": p.get("nutriscore", "?").upper(),
                "NOVA": str(p.get("nova", "?")),
                "Sucres": Formatters.format_nutrient(p.get("sugars", 0)),
                "Sel": Formatters.format_nutrient(p.get("salt", 0)),
                "Graisses sat.": Formatters.format_nutrient(p.get("saturated_fat", 0)),
                "Fibres": Formatters.format_nutrient(p.get("fiber", 0)),
                "Protéines": Formatters.format_nutrient(p.get("proteins", 0)),
            })

        return formatted

    @staticmethod
    def truncate_text(
        text: str,
        max_length: int = 100,
        suffix: str = "..."
    ) -> str:
        """
        Tronque un texte à une longueur maximale.

        Args:
            text: Texte à tronquer.
            max_length: Longueur maximale.
            suffix: Suffixe à ajouter si tronqué.

        Returns:
            Texte tronqué.
        """
        if not text:
            return ""

        if len(text) <= max_length:
            return text

        # Tronquer au dernier espace
        truncated = text[:max_length - len(suffix)]
        last_space = truncated.rfind(" ")

        if last_space > max_length // 2:
            truncated = truncated[:last_space]

        return truncated + suffix

    @staticmethod
    def format_level_indicator(level: str) -> str:
        """
        Formate un indicateur de niveau (feu tricolore).

        Args:
            level: Niveau (low, medium, high).

        Returns:
            Emoji correspondant.
        """
        indicators = {
            "low": "🟢",
            "medium": "🟡",
            "high": "🔴",
        }
        return indicators.get(level.lower(), "⚪")

    @staticmethod
    def format_score_emoji(nutriscore: str) -> str:
        """
        Retourne un emoji selon le Nutri-Score.

        Args:
            nutriscore: Grade (a-e).

        Returns:
            Emoji correspondant.
        """
        emojis = {
            "a": "🌟",
            "b": "👍",
            "c": "👌",
            "d": "⚠️",
            "e": "❌",
        }
        return emojis.get(nutriscore.lower(), "❓")
