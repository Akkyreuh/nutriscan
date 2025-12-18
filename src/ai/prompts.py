"""
Templates de prompts pour l'analyse nutritionnelle.

Contient les 6 prompts principaux pour les différents cas d'usage IA.
"""


class Prompts:
    """Collection de prompts pour NutriScan."""

    # ==========================================
    # Prompt 1: Analyse de produit
    # ==========================================
    PRODUCT_ANALYSIS = """Tu es nutritionniste. Analyse ce produit en 150 mots max:

Produit: {name} | Nutri-Score: {nutriscore} | NOVA: {nova}
Nutriments/100g: {nutriments}
Ingrédients: {ingredients}

Fournis:
1. Synthèse (bon/moyen/mauvais)
2. Explication scores simples
3. Points préoccupants (sucre, additifs...)
4. Points positifs
5. 2 recommandations

Ton bienveillant."""

    # ==========================================
    # Prompt 2: Alternatives
    # ==========================================
    ALTERNATIVES = """Explique pourquoi {alternative} est plus sain que {original}.
Scores: {scores_comparison}
2-3 phrases avec chiffres concrets."""

    # ==========================================
    # Prompt 3: Comparaison de produits
    # ==========================================
    COMPARISON = """Compare ces {n} produits et classe-les du meilleur au pire:
{products}

Fournis: Classement + justification + recommandation finale. 150 mots max."""

    # ==========================================
    # Prompt 4: Système Chatbot
    # ==========================================
    CHATBOT_SYSTEM = """Tu es NutriBot, assistant nutrition bienveillant.
Contexte produit: {current_product}
Réponds en 100 mots max. Pas de conseils médicaux. Suggère un professionnel si besoin."""

    # ==========================================
    # Prompt 5: Explication d'ingrédient
    # ==========================================
    INGREDIENT_EXPLAIN = """Explique {ingredient} ({code}):
1. Nature
2. Rôle dans le produit
3. Risques éventuels
4. Niveau de préoccupation: 🟢 (ok) / 🟡 (modération) / 🔴 (éviter)

80 mots max."""

    # ==========================================
    # Prompt 6: Vérification régime alimentaire
    # ==========================================
    DIETARY_CHECK = """Régime: {diet} | Produit: {product}
Compatible? ✅ (oui) / ⚠️ (attention) / ❌ (non) + raison + alternatives si besoin. 80 mots."""

    # ==========================================
    # Méthodes de formatage
    # ==========================================

    @classmethod
    def format_product_analysis(
        cls,
        name: str,
        nutriscore: str,
        nova: int,
        nutriments: dict,
        ingredients: str
    ) -> str:
        """
        Formate le prompt d'analyse de produit.

        Args:
            name: Nom du produit.
            nutriscore: Grade Nutri-Score.
            nova: Groupe NOVA.
            nutriments: Dictionnaire des nutriments.
            ingredients: Texte des ingrédients.

        Returns:
            Prompt formaté.
        """
        nutriments_str = ", ".join([
            f"{k}: {v}g" for k, v in nutriments.items()
            if isinstance(v, (int, float)) and v > 0
        ])

        return cls.PRODUCT_ANALYSIS.format(
            name=name,
            nutriscore=nutriscore.upper(),
            nova=nova,
            nutriments=nutriments_str or "Non disponible",
            ingredients=ingredients[:500] if ingredients else "Non disponible"
        )

    @classmethod
    def format_alternatives(
        cls,
        original: str,
        alternative: str,
        scores_comparison: str
    ) -> str:
        """
        Formate le prompt d'alternatives.

        Args:
            original: Nom du produit original.
            alternative: Nom de l'alternative.
            scores_comparison: Comparaison des scores.

        Returns:
            Prompt formaté.
        """
        return cls.ALTERNATIVES.format(
            original=original,
            alternative=alternative,
            scores_comparison=scores_comparison
        )

    @classmethod
    def format_comparison(cls, products: list) -> str:
        """
        Formate le prompt de comparaison.

        Args:
            products: Liste de dictionnaires produits.

        Returns:
            Prompt formaté.
        """
        products_text = ""
        for i, p in enumerate(products, 1):
            products_text += f"""
Produit {i}: {p.get('name', 'Inconnu')}
- Nutri-Score: {p.get('nutriscore', 'N/A').upper()}
- NOVA: {p.get('nova', 'N/A')}
- Sucres: {p.get('sugars', 0)}g | Sel: {p.get('salt', 0)}g
- Graisses sat.: {p.get('saturated_fat', 0)}g | Fibres: {p.get('fiber', 0)}g
"""
        return cls.COMPARISON.format(n=len(products), products=products_text)

    @classmethod
    def format_chatbot_system(cls, current_product: str = "Aucun") -> str:
        """
        Formate le prompt système du chatbot.

        Args:
            current_product: Produit en cours d'analyse.

        Returns:
            Prompt système formaté.
        """
        return cls.CHATBOT_SYSTEM.format(current_product=current_product)

    @classmethod
    def format_ingredient_explain(cls, ingredient: str, code: str = "") -> str:
        """
        Formate le prompt d'explication d'ingrédient.

        Args:
            ingredient: Nom de l'ingrédient.
            code: Code additif (ex: E330).

        Returns:
            Prompt formaté.
        """
        return cls.INGREDIENT_EXPLAIN.format(
            ingredient=ingredient,
            code=code or "N/A"
        )

    @classmethod
    def format_dietary_check(cls, diet: str, product: str) -> str:
        """
        Formate le prompt de vérification de régime.

        Args:
            diet: Type de régime (végétarien, sans gluten, etc.).
            product: Nom du produit.

        Returns:
            Prompt formaté.
        """
        return cls.DIETARY_CHECK.format(diet=diet, product=product)
