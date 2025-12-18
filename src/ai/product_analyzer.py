"""
Analyseur de produits avec IA.

Utilise Mistral pour des analyses nutritionnelles détaillées.
"""

from typing import Optional
from dataclasses import dataclass

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings
from .llm_client import llm_client
from .prompts import Prompts
from src.data.openfoodfacts_client import Product
from src.data.nutrition_processor import nutrition_processor, NutritionAnalysis


@dataclass
class ProductAnalysisResult:
    """
    Résultat d'analyse IA d'un produit.

    Attributes:
        product_name: Nom du produit analysé.
        analysis_text: Texte de l'analyse IA.
        nutrition_analysis: Analyse nutritionnelle calculée.
        success: True si l'analyse IA a réussi.
        error: Message d'erreur si échec.
    """
    product_name: str
    analysis_text: str
    nutrition_analysis: NutritionAnalysis
    success: bool = True
    error: Optional[str] = None


class ProductAnalyzer:
    """
    Analyseur de produits alimentaires avec IA.

    Combine l'analyse nutritionnelle calculée avec l'interprétation IA.
    """

    def __init__(self):
        """Initialise l'analyseur."""
        pass

    def analyze(self, product: Product) -> ProductAnalysisResult:
        """
        Analyse un produit avec l'IA.

        Args:
            product: Produit à analyser.

        Returns:
            ProductAnalysisResult avec l'analyse complète.
        """
        # Analyse nutritionnelle calculée
        nutrition = nutrition_processor.analyze_product(product)

        # Préparer les nutriments pour le prompt
        nutriments = {
            "Énergie": f"{nutrition.energy_kcal} kcal",
            "Sucres": f"{nutrition.sugars}g",
            "Sel": f"{nutrition.salt}g",
            "Graisses": f"{nutrition.fat}g",
            "Graisses sat.": f"{nutrition.saturated_fat}g",
            "Fibres": f"{nutrition.fiber}g",
            "Protéines": f"{nutrition.proteins}g",
        }

        # Générer le prompt
        prompt = Prompts.format_product_analysis(
            name=f"{product.name} ({product.brands})" if product.brands else product.name,
            nutriscore=nutrition.nutriscore_grade,
            nova=nutrition.nova_group,
            nutriments=nutriments,
            ingredients=product.ingredients_text
        )

        try:
            # Appel IA (Mistral par défaut)
            analysis_text = llm_client.chat(
                prompt=prompt,
                use_fallback=False,  # Utiliser Mistral
                temperature=0.5,
                max_tokens=400
            )

            return ProductAnalysisResult(
                product_name=product.name,
                analysis_text=analysis_text,
                nutrition_analysis=nutrition,
                success=True
            )

        except Exception as e:
            # Fallback: analyse basique sans IA
            fallback_text = self._generate_fallback_analysis(product, nutrition)
            return ProductAnalysisResult(
                product_name=product.name,
                analysis_text=fallback_text,
                nutrition_analysis=nutrition,
                success=False,
                error=str(e)
            )

    def _generate_fallback_analysis(
        self,
        product: Product,
        nutrition: NutritionAnalysis
    ) -> str:
        """
        Génère une analyse basique sans IA.

        Args:
            product: Produit analysé.
            nutrition: Analyse nutritionnelle.

        Returns:
            Texte d'analyse.
        """
        # Description Nutri-Score
        nutriscore_desc = nutrition_processor.get_nutriscore_description(
            nutrition.nutriscore_grade
        )

        # Description NOVA
        nova_desc = nutrition_processor.get_nova_description(nutrition.nova_group)

        # Synthèse
        if nutrition.nutriscore_grade.lower() in ["a", "b"]:
            synthese = "✅ **Bon choix nutritionnel**"
        elif nutrition.nutriscore_grade.lower() == "c":
            synthese = "🟡 **Qualité nutritionnelle moyenne**"
        else:
            synthese = "🔴 **À consommer avec modération**"

        # Points positifs
        positives = []
        if nutrition.fiber >= 3:
            positives.append("✓ Bonne source de fibres")
        if nutrition.proteins >= 10:
            positives.append("✓ Riche en protéines")
        if nutrition.sugars <= 5:
            positives.append("✓ Faible en sucres")
        if nutrition.salt <= 0.3:
            positives.append("✓ Faible en sel")

        # Points d'attention
        negatives = []
        if nutrition.sugars > 12.5:
            negatives.append("⚠️ Teneur élevée en sucres")
        if nutrition.salt > 1.5:
            negatives.append("⚠️ Teneur élevée en sel")
        if nutrition.saturated_fat > 5:
            negatives.append("⚠️ Teneur élevée en graisses saturées")
        if nutrition.nova_group == 4:
            negatives.append("⚠️ Produit ultra-transformé")

        # Construction du texte
        analysis = f"""### {synthese}

**Nutri-Score {nutrition.nutriscore_grade.upper()}** : {nutriscore_desc}
**NOVA {nutrition.nova_group}** : {nova_desc}

"""
        if positives:
            analysis += "**Points positifs :**\n"
            for p in positives:
                analysis += f"- {p}\n"
            analysis += "\n"

        if negatives:
            analysis += "**Points d'attention :**\n"
            for n in negatives:
                analysis += f"- {n}\n"
            analysis += "\n"

        # Recommandation
        if nutrition.nutriscore_grade.lower() in ["a", "b"]:
            reco = "Ce produit peut être consommé régulièrement dans le cadre d'une alimentation équilibrée."
        elif nutrition.nutriscore_grade.lower() == "c":
            reco = "Ce produit peut être consommé occasionnellement. Variez votre alimentation."
        else:
            reco = "Limitez la consommation de ce produit. Privilégiez des alternatives avec un meilleur Nutri-Score."

        analysis += f"**Recommandation :** {reco}"

        return analysis

    def get_quick_summary(self, product: Product) -> dict:
        """
        Génère un résumé rapide sans appel IA.

        Args:
            product: Produit à résumer.

        Returns:
            Dictionnaire avec les informations clés.
        """
        nutrition = nutrition_processor.analyze_product(product)

        # Déterminer les alertes
        alerts = []
        if nutrition.sugars > 22.5:
            alerts.append({"type": "sugar", "level": "high", "message": "Très sucré"})
        elif nutrition.sugars > 12.5:
            alerts.append({"type": "sugar", "level": "medium", "message": "Sucré"})

        if nutrition.salt > 2.3:
            alerts.append({"type": "salt", "level": "high", "message": "Très salé"})
        elif nutrition.salt > 1.5:
            alerts.append({"type": "salt", "level": "medium", "message": "Salé"})

        if nutrition.saturated_fat > 6:
            alerts.append({"type": "fat", "level": "high", "message": "Gras saturés élevés"})

        if nutrition.nova_group == 4:
            alerts.append({"type": "nova", "level": "high", "message": "Ultra-transformé"})

        # Points positifs
        positives = []
        if nutrition.fiber >= 6:
            positives.append("Riche en fibres")
        elif nutrition.fiber >= 3:
            positives.append("Source de fibres")

        if nutrition.proteins >= 20:
            positives.append("Très riche en protéines")
        elif nutrition.proteins >= 10:
            positives.append("Riche en protéines")

        return {
            "nutriscore": nutrition.nutriscore_grade,
            "nova": nutrition.nova_group,
            "alerts": alerts,
            "positives": positives,
            "macros": {
                "proteins_pct": nutrition.protein_pct,
                "carbs_pct": nutrition.carbs_pct,
                "fat_pct": nutrition.fat_pct,
            },
            "nutrition": nutrition,
        }


# Instance singleton
product_analyzer = ProductAnalyzer()
