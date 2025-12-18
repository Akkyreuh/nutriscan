"""
Moteur de recommandations d'alternatives.

Suggère des produits plus sains avec justifications IA.
"""

from typing import Optional, List
from dataclasses import dataclass

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings
from .llm_client import llm_client
from .prompts import Prompts
from src.data.openfoodfacts_client import Product, off_client
from src.data.nutrition_processor import nutrition_processor


@dataclass
class RecommendationResult:
    """
    Résultat des recommandations.

    Attributes:
        original_product: Nom du produit original.
        alternatives: Liste des alternatives trouvées via API.
        ai_analysis: Analyse IA des alternatives.
        success: True si l'analyse IA a réussi.
        error: Message d'erreur si échec.
    """
    original_product: str
    alternatives: List[Product]
    ai_analysis: str
    success: bool = True
    error: Optional[str] = None


class RecommendationEngine:
    """
    Moteur de recommandations d'alternatives plus saines.

    Combine la recherche API avec l'analyse IA.
    """

    def __init__(self):
        """Initialise le moteur."""
        pass

    def _identify_issues(self, product: Product) -> List[str]:
        """
        Identifie les problèmes nutritionnels d'un produit.

        Args:
            product: Produit à analyser.

        Returns:
            Liste des problèmes identifiés.
        """
        issues = []
        nutrition = nutrition_processor.analyze_product(product)

        if nutrition.sugars > 12.5:
            issues.append(f"sucres élevés ({nutrition.sugars}g/100g)")
        if nutrition.salt > 1.5:
            issues.append(f"sel élevé ({nutrition.salt}g/100g)")
        if nutrition.saturated_fat > 5:
            issues.append(f"graisses saturées ({nutrition.saturated_fat}g/100g)")
        if nutrition.nova_group == 4:
            issues.append("ultra-transformé (NOVA 4)")
        if nutrition.nutriscore_grade.lower() in ["d", "e"]:
            issues.append(f"Nutri-Score {nutrition.nutriscore_grade.upper()}")

        return issues if issues else ["qualité nutritionnelle à améliorer"]

    def get_recommendations(
        self,
        product: Product,
        limit: int = 5
    ) -> RecommendationResult:
        """
        Génère des recommandations d'alternatives.

        Args:
            product: Produit de référence.
            limit: Nombre d'alternatives.

        Returns:
            RecommendationResult avec les alternatives.
        """
        # 1. Chercher des alternatives via l'API
        alternatives = off_client.find_alternatives(
            product=product,
            limit=limit,
            better_nutriscore=True
        )

        # 2. Si pas d'alternatives trouvées
        if not alternatives:
            return RecommendationResult(
                original_product=product.name,
                alternatives=[],
                ai_analysis=self._generate_no_alternatives_message(product),
                success=True
            )

        # 3. Générer l'analyse IA pour chaque alternative
        try:
            ai_analysis = self._generate_alternatives_analysis(product, alternatives)
            return RecommendationResult(
                original_product=product.name,
                alternatives=alternatives,
                ai_analysis=ai_analysis,
                success=True
            )

        except Exception as e:
            # Fallback sans IA
            fallback_text = self._generate_fallback_analysis(product, alternatives)
            return RecommendationResult(
                original_product=product.name,
                alternatives=alternatives,
                ai_analysis=fallback_text,
                success=False,
                error=str(e)
            )

    def _generate_alternatives_analysis(
        self,
        original: Product,
        alternatives: List[Product]
    ) -> str:
        """
        Génère l'analyse IA des alternatives.

        Args:
            original: Produit original.
            alternatives: Liste des alternatives.

        Returns:
            Texte d'analyse.
        """
        analyses = []

        for alt in alternatives[:3]:  # Limiter à 3 pour l'IA
            # Comparaison des scores
            orig_nutrition = nutrition_processor.analyze_product(original)
            alt_nutrition = nutrition_processor.analyze_product(alt)

            scores_comparison = (
                f"Original: Nutri-Score {orig_nutrition.nutriscore_grade.upper()}, "
                f"NOVA {orig_nutrition.nova_group}, "
                f"Sucres {orig_nutrition.sugars}g | "
                f"Alternative: Nutri-Score {alt_nutrition.nutriscore_grade.upper()}, "
                f"NOVA {alt_nutrition.nova_group}, "
                f"Sucres {alt_nutrition.sugars}g"
            )

            prompt = Prompts.format_alternatives(
                original=original.name,
                alternative=alt.name,
                scores_comparison=scores_comparison
            )

            try:
                analysis = llm_client.chat(
                    prompt=prompt,
                    use_fallback=False,
                    temperature=0.5,
                    max_tokens=150
                )
                analyses.append(f"### {alt.name}\n{analysis}")
            except Exception:
                # Fallback pour cette alternative
                analyses.append(
                    f"### {alt.name}\n"
                    f"Nutri-Score {alt_nutrition.nutriscore_grade.upper()} "
                    f"(meilleur que {orig_nutrition.nutriscore_grade.upper()})"
                )

        return "\n\n".join(analyses)

    def _generate_fallback_analysis(
        self,
        original: Product,
        alternatives: List[Product]
    ) -> str:
        """
        Génère une analyse basique sans IA.

        Args:
            original: Produit original.
            alternatives: Liste des alternatives.

        Returns:
            Texte d'analyse.
        """
        orig_nutrition = nutrition_processor.analyze_product(original)
        text = "## Alternatives recommandées\n\n"

        for i, alt in enumerate(alternatives, 1):
            alt_nutrition = nutrition_processor.analyze_product(alt)

            text += f"""### {i}. {alt.name}
- **Marque:** {alt.brands or 'Non spécifiée'}
- **Nutri-Score:** {alt_nutrition.nutriscore_grade.upper()} (vs {orig_nutrition.nutriscore_grade.upper()})
- **NOVA:** {alt_nutrition.nova_group}
- **Sucres:** {alt_nutrition.sugars}g (vs {orig_nutrition.sugars}g)
- **Sel:** {alt_nutrition.salt}g (vs {orig_nutrition.salt}g)

"""

        return text

    def _generate_no_alternatives_message(self, product: Product) -> str:
        """
        Génère un message quand aucune alternative n'est trouvée.

        Args:
            product: Produit original.

        Returns:
            Message explicatif.
        """
        return """## Aucune alternative trouvée

Nous n'avons pas trouvé d'alternative avec un meilleur Nutri-Score dans la même catégorie.

### Conseils généraux :
- Privilégiez les produits avec un Nutri-Score A ou B
- Optez pour des produits moins transformés (NOVA 1 ou 2)
- Vérifiez la liste des ingrédients : plus elle est courte, mieux c'est
- Préférez les versions "nature" ou "sans sucres ajoutés"
"""

    def compare_products(self, products: List[Product]) -> str:
        """
        Compare plusieurs produits avec l'IA.

        Args:
            products: Liste de produits à comparer.

        Returns:
            Texte de comparaison.
        """
        if len(products) < 2:
            return "Veuillez sélectionner au moins 2 produits à comparer."

        if len(products) > settings.max_comparison_products:
            products = products[:settings.max_comparison_products]

        # Préparer les données pour le prompt
        products_data = []
        for p in products:
            nutrition = nutrition_processor.analyze_product(p)
            products_data.append({
                "name": f"{p.name} ({p.brands})" if p.brands else p.name,
                "nutriscore": nutrition.nutriscore_grade,
                "nova": nutrition.nova_group,
                "sugars": nutrition.sugars,
                "salt": nutrition.salt,
                "saturated_fat": nutrition.saturated_fat,
                "fiber": nutrition.fiber,
                "proteins": nutrition.proteins,
            })

        # Générer le prompt
        prompt = Prompts.format_comparison(products_data)

        try:
            return llm_client.chat(
                prompt=prompt,
                use_fallback=False,
                temperature=0.5,
                max_tokens=500
            )
        except Exception as e:
            # Fallback
            return self._generate_fallback_comparison(products)

    def _generate_fallback_comparison(self, products: List[Product]) -> str:
        """
        Génère une comparaison basique sans IA.

        Args:
            products: Liste de produits.

        Returns:
            Texte de comparaison.
        """
        summary = nutrition_processor.get_comparison_summary(products)

        text = "## Comparaison des produits\n\n"
        text += f"**Meilleur Nutri-Score:** {summary.get('best_nutriscore', 'N/A')}\n"
        text += f"**Meilleur NOVA:** {summary.get('best_nova', 'N/A')}\n"
        text += f"**Moins de sucres:** {summary.get('lowest_sugar', 'N/A')}\n"
        text += f"**Moins de sel:** {summary.get('lowest_salt', 'N/A')}\n"
        text += f"**Plus de fibres:** {summary.get('highest_fiber', 'N/A')}\n"
        text += f"**Plus de protéines:** {summary.get('highest_protein', 'N/A')}\n"

        return text

    def get_quick_alternatives(
        self,
        product: Product,
        limit: int = 3
    ) -> List[dict]:
        """
        Récupère rapidement des alternatives sans IA.

        Args:
            product: Produit de référence.
            limit: Nombre d'alternatives.

        Returns:
            Liste de dictionnaires avec les alternatives.
        """
        alternatives = off_client.find_alternatives(
            product=product,
            limit=limit,
            better_nutriscore=True
        )

        return [
            {
                "code": alt.code,
                "name": alt.name,
                "brands": alt.brands,
                "nutriscore": alt.nutriscore_grade,
                "nova": alt.nova_group,
                "image_url": alt.image_small_url or alt.image_url,
            }
            for alt in alternatives
        ]


# Instance singleton
recommendation_engine = RecommendationEngine()
