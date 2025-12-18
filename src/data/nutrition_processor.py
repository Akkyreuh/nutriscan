"""
Processeur de données nutritionnelles.

Calculs Nutri-Score, NOVA, analyses et comparaisons de produits.
Basé sur les recommandations ANSES et les formules officielles.
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional
from enum import Enum

import pandas as pd

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings


class NutrientLevel(Enum):
    """Niveau d'un nutriment (feu tricolore)."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class NutritionAnalysis:
    """
    Résultat d'analyse nutritionnelle complète.

    Attributes:
        energy_kcal: Énergie en kcal/100g.
        proteins: Protéines en g/100g.
        carbohydrates: Glucides en g/100g.
        sugars: Sucres en g/100g.
        fat: Matières grasses en g/100g.
        saturated_fat: Acides gras saturés en g/100g.
        fiber: Fibres en g/100g.
        salt: Sel en g/100g.
        nutriscore_grade: Grade Nutri-Score (a-e).
        nutriscore_score: Score numérique.
        nova_group: Groupe NOVA (1-4).
        protein_pct: % des calories provenant des protéines.
        carbs_pct: % des calories provenant des glucides.
        fat_pct: % des calories provenant des lipides.
    """
    energy_kcal: float
    proteins: float
    carbohydrates: float
    sugars: float
    fat: float
    saturated_fat: float
    fiber: float
    salt: float
    sodium: float = 0.0
    
    # Niveaux (feu tricolore)
    sugar_level: NutrientLevel = NutrientLevel.MEDIUM
    salt_level: NutrientLevel = NutrientLevel.MEDIUM
    fat_level: NutrientLevel = NutrientLevel.MEDIUM
    saturated_fat_level: NutrientLevel = NutrientLevel.MEDIUM

    # Scores
    nutriscore_grade: str = "unknown"
    nutriscore_score: int = 0
    nova_group: int = 0

    # Répartition macros (%)
    protein_pct: float = 0.0
    carbs_pct: float = 0.0
    fat_pct: float = 0.0


class NutritionProcessor:
    """
    Processeur pour les calculs nutritionnels.

    Implémente les formules officielles Nutri-Score et les analyses NOVA.
    """

    def __init__(self):
        """Initialise le processeur avec les seuils de configuration."""
        self.thresholds = settings.NUTRITION_THRESHOLDS
        self.daily_values = settings.DAILY_VALUES

    def get_nutrient_level(self, nutrient: str, value: float) -> NutrientLevel:
        """
        Détermine le niveau d'un nutriment (feu tricolore).

        Args:
            nutrient: Nom du nutriment (sugar, salt, fat, saturated_fat).
            value: Valeur pour 100g.

        Returns:
            Niveau LOW, MEDIUM ou HIGH.
        """
        thresholds = self.thresholds.get(nutrient, {})
        low = thresholds.get("low", 0)
        medium = thresholds.get("medium", float("inf"))

        if value <= low:
            return NutrientLevel.LOW
        elif value <= medium:
            return NutrientLevel.MEDIUM
        else:
            return NutrientLevel.HIGH

    def calculate_nutriscore(
        self,
        energy_kcal: float,
        sugars: float,
        saturated_fat: float,
        sodium: float,
        fiber: float,
        proteins: float,
        fruits_vegetables_pct: float = 0,
        is_beverage: bool = False
    ) -> Tuple[str, int]:
        """
        Calcule le Nutri-Score selon la formule officielle simplifiée.

        Args:
            energy_kcal: Énergie en kcal/100g.
            sugars: Sucres en g/100g.
            saturated_fat: Acides gras saturés en g/100g.
            sodium: Sodium en g/100g.
            fiber: Fibres en g/100g.
            proteins: Protéines en g/100g.
            fruits_vegetables_pct: % fruits/légumes/légumineuses.
            is_beverage: True si c'est une boisson.

        Returns:
            Tuple (grade A-E, score numérique).
        """
        # ==========================================
        # Points négatifs (N) - 0 à 40 points
        # ==========================================
        negative_points = 0

        # Énergie (kJ) - conversion: 1 kcal = 4.184 kJ
        energy_kj = energy_kcal * 4.184
        if is_beverage:
            energy_thresholds = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270]
        else:
            energy_thresholds = [335, 670, 1005, 1340, 1675, 2010, 2345, 2680, 3015, 3350]
        
        for i, threshold in enumerate(energy_thresholds):
            if energy_kj <= threshold:
                negative_points += i
                break
        else:
            negative_points += 10

        # Sucres
        if is_beverage:
            sugar_thresholds = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5]
        else:
            sugar_thresholds = [4.5, 9, 13.5, 18, 22.5, 27, 31, 36, 40, 45]
        
        for i, threshold in enumerate(sugar_thresholds):
            if sugars <= threshold:
                negative_points += i
                break
        else:
            negative_points += 10

        # Acides gras saturés
        sat_fat_thresholds = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        for i, threshold in enumerate(sat_fat_thresholds):
            if saturated_fat <= threshold:
                negative_points += i
                break
        else:
            negative_points += 10

        # Sodium (en mg, donc sodium * 1000 si en g)
        sodium_mg = sodium * 1000 if sodium < 10 else sodium
        sodium_thresholds = [90, 180, 270, 360, 450, 540, 630, 720, 810, 900]
        for i, threshold in enumerate(sodium_thresholds):
            if sodium_mg <= threshold:
                negative_points += i
                break
        else:
            negative_points += 10

        # ==========================================
        # Points positifs (P) - 0 à 15 points
        # ==========================================
        positive_points = 0

        # Fibres
        fiber_thresholds = [0.9, 1.9, 2.8, 3.7, 4.7]
        for i, threshold in enumerate(fiber_thresholds):
            if fiber <= threshold:
                positive_points += i
                break
        else:
            positive_points += 5

        # Protéines
        protein_thresholds = [1.6, 3.2, 4.8, 6.4, 8.0]
        for i, threshold in enumerate(protein_thresholds):
            if proteins <= threshold:
                positive_points += i
                break
        else:
            positive_points += 5

        # Fruits, légumes, légumineuses
        if fruits_vegetables_pct > 80:
            positive_points += 5
        elif fruits_vegetables_pct > 60:
            positive_points += 4
        elif fruits_vegetables_pct > 40:
            positive_points += 2
        elif fruits_vegetables_pct > 0:
            positive_points += 1

        # ==========================================
        # Score final
        # ==========================================
        # Règle spéciale: si N >= 11 et fruits < 80%, protéines non comptées
        if negative_points >= 11 and fruits_vegetables_pct < 80:
            score = negative_points - (positive_points - min(5, proteins // 1.6))
        else:
            score = negative_points - positive_points

        # Détermination du grade
        if is_beverage:
            if score <= 1:
                grade = "a"
            elif score <= 5:
                grade = "b"
            elif score <= 9:
                grade = "c"
            elif score <= 11:
                grade = "d"
            else:
                grade = "e"
        else:
            if score <= -1:
                grade = "a"
            elif score <= 2:
                grade = "b"
            elif score <= 10:
                grade = "c"
            elif score <= 18:
                grade = "d"
            else:
                grade = "e"

        return grade, int(score)

    def get_nova_group(self, ingredients_text: str, additives: List[str]) -> int:
        """
        Détermine le groupe NOVA basé sur les ingrédients.

        Args:
            ingredients_text: Texte des ingrédients.
            additives: Liste des additifs.

        Returns:
            Groupe NOVA (1-4).
        """
        if not ingredients_text and not additives:
            return 0  # Inconnu

        ingredients_lower = ingredients_text.lower()

        # Indicateurs NOVA 4 (ultra-transformés)
        nova4_indicators = [
            "sirop de glucose", "sirop de fructose", "isoglucose",
            "maltodextrine", "dextrose", "amidon modifié",
            "protéines hydrolysées", "isolat de protéine",
            "huile hydrogénée", "graisse hydrogénée",
            "exhausteur", "arôme", "colorant", "édulcorant",
            "émulsifiant", "épaississant", "gélifiant",
            "e1", "e2", "e3", "e4", "e5", "e6", "e9",
        ]

        # Indicateurs NOVA 3 (transformés)
        nova3_indicators = [
            "conserve", "fumé", "salé", "sucré",
            "huile", "beurre", "crème", "fromage",
        ]

        # Indicateurs NOVA 2 (ingrédients culinaires)
        nova2_indicators = [
            "huile d'olive", "huile de colza", "beurre",
            "sucre", "sel", "farine", "amidon",
        ]

        # Vérifier NOVA 4
        if additives and len(additives) > 3:
            return 4

        for indicator in nova4_indicators:
            if indicator in ingredients_lower:
                return 4

        # Vérifier NOVA 3
        for indicator in nova3_indicators:
            if indicator in ingredients_lower:
                return 3

        # Vérifier NOVA 2
        for indicator in nova2_indicators:
            if indicator in ingredients_lower:
                return 2

        # Par défaut NOVA 1 (non transformé)
        return 1

    def get_nova_description(self, nova_group: int) -> str:
        """Retourne la description du groupe NOVA."""
        descriptions = {
            1: "Aliments non transformés ou transformés minimalement",
            2: "Ingrédients culinaires transformés",
            3: "Aliments transformés",
            4: "Produits alimentaires ultra-transformés",
            0: "Groupe NOVA inconnu",
        }
        return descriptions.get(nova_group, descriptions[0])

    def get_nutriscore_description(self, grade: str) -> str:
        """Retourne la description du Nutri-Score."""
        descriptions = {
            "a": "Excellente qualité nutritionnelle",
            "b": "Bonne qualité nutritionnelle",
            "c": "Qualité nutritionnelle moyenne",
            "d": "Qualité nutritionnelle médiocre",
            "e": "Qualité nutritionnelle faible",
            "unknown": "Qualité nutritionnelle inconnue",
        }
        return descriptions.get(grade.lower(), descriptions["unknown"])

    def calculate_macros_percentage(
        self,
        proteins: float,
        carbohydrates: float,
        fat: float
    ) -> Tuple[float, float, float]:
        """
        Calcule les pourcentages de macronutriments.

        Args:
            proteins: Protéines en g/100g.
            carbohydrates: Glucides en g/100g.
            fat: Lipides en g/100g.

        Returns:
            Tuple (protéines %, glucides %, lipides %).
        """
        # Calories par gramme
        protein_cal = proteins * 4
        carbs_cal = carbohydrates * 4
        fat_cal = fat * 9

        total_cal = protein_cal + carbs_cal + fat_cal

        if total_cal == 0:
            return 0.0, 0.0, 0.0

        return (
            round(protein_cal / total_cal * 100, 1),
            round(carbs_cal / total_cal * 100, 1),
            round(fat_cal / total_cal * 100, 1),
        )

    def get_daily_value_percentage(self, nutrient: str, value: float) -> float:
        """
        Calcule le pourcentage des apports journaliers recommandés.

        Args:
            nutrient: Nom du nutriment.
            value: Valeur pour 100g.

        Returns:
            Pourcentage des AJR.
        """
        dv = self.daily_values.get(nutrient, 0)
        if dv == 0:
            return 0.0
        return round(value / dv * 100, 1)

    def detect_allergens(self, product) -> List[str]:
        """
        Détecte les allergènes dans un produit.

        Args:
            product: Instance de Product.

        Returns:
            Liste des allergènes détectés.
        """
        return product.allergens if hasattr(product, 'allergens') else []

    def analyze_product(self, product) -> NutritionAnalysis:
        """
        Analyse nutritionnelle complète d'un produit.

        Args:
            product: Instance de Product.

        Returns:
            NutritionAnalysis avec tous les calculs.
        """
        # Extraction des valeurs
        energy = product.energy_kcal
        proteins = product.proteins
        carbs = product.carbohydrates
        sugars = product.sugars
        fat = product.fat
        sat_fat = product.saturated_fat
        fiber = product.fiber
        salt = product.salt
        sodium = product.sodium if product.sodium else salt / 2.5

        # Calcul des niveaux (feu tricolore)
        sugar_level = self.get_nutrient_level("sugar", sugars)
        salt_level = self.get_nutrient_level("salt", salt)
        fat_level = self.get_nutrient_level("fat", fat)
        sat_fat_level = self.get_nutrient_level("saturated_fat", sat_fat)

        # Calcul des macros
        protein_pct, carbs_pct, fat_pct = self.calculate_macros_percentage(
            proteins, carbs, fat
        )

        # Nutri-Score
        nutriscore_grade = product.nutriscore_grade
        if nutriscore_grade == "unknown" or not nutriscore_grade:
            nutriscore_grade, nutriscore_score = self.calculate_nutriscore(
                energy, sugars, sat_fat, sodium, fiber, proteins
            )
        else:
            # Approximation du score numérique
            score_map = {"a": -5, "b": 0, "c": 5, "d": 12, "e": 20}
            nutriscore_score = score_map.get(nutriscore_grade.lower(), 0)

        # NOVA
        nova_group = product.nova_group
        if nova_group == 0:
            nova_group = self.get_nova_group(
                product.ingredients_text,
                product.additives
            )

        return NutritionAnalysis(
            energy_kcal=energy,
            proteins=proteins,
            carbohydrates=carbs,
            sugars=sugars,
            fat=fat,
            saturated_fat=sat_fat,
            fiber=fiber,
            salt=salt,
            sodium=sodium,
            sugar_level=sugar_level,
            salt_level=salt_level,
            fat_level=fat_level,
            saturated_fat_level=sat_fat_level,
            nutriscore_grade=nutriscore_grade,
            nutriscore_score=nutriscore_score,
            nova_group=nova_group,
            protein_pct=protein_pct,
            carbs_pct=carbs_pct,
            fat_pct=fat_pct,
        )

    def compare_products(self, products: List) -> pd.DataFrame:
        """
        Compare plusieurs produits et retourne un DataFrame.

        Args:
            products: Liste de Product.

        Returns:
            DataFrame avec la comparaison.
        """
        if not products:
            return pd.DataFrame()

        data = []
        for p in products:
            analysis = self.analyze_product(p)
            data.append({
                "Produit": p.name,
                "Marque": p.brands,
                "Nutri-Score": analysis.nutriscore_grade.upper(),
                "NOVA": analysis.nova_group,
                "Énergie (kcal)": analysis.energy_kcal,
                "Sucres (g)": analysis.sugars,
                "Sel (g)": analysis.salt,
                "Graisses sat. (g)": analysis.saturated_fat,
                "Fibres (g)": analysis.fiber,
                "Protéines (g)": analysis.proteins,
            })

        df = pd.DataFrame(data)
        return df

    def get_comparison_summary(self, products: List) -> dict:
        """
        Génère un résumé de comparaison avec le meilleur produit par critère.

        Args:
            products: Liste de Product.

        Returns:
            Dictionnaire avec les résultats.
        """
        if not products:
            return {}

        analyses = [(p, self.analyze_product(p)) for p in products]

        nutriscore_order = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "unknown": 6}

        return {
            "products": [p.name for p, _ in analyses],
            "best_nutriscore": min(
                analyses,
                key=lambda x: nutriscore_order.get(x[1].nutriscore_grade.lower(), 6)
            )[0].name,
            "best_nova": min(
                analyses,
                key=lambda x: x[1].nova_group if x[1].nova_group > 0 else 5
            )[0].name,
            "lowest_sugar": min(analyses, key=lambda x: x[1].sugars)[0].name,
            "lowest_salt": min(analyses, key=lambda x: x[1].salt)[0].name,
            "highest_fiber": max(analyses, key=lambda x: x[1].fiber)[0].name,
            "highest_protein": max(analyses, key=lambda x: x[1].proteins)[0].name,
        }


# Instance singleton
nutrition_processor = NutritionProcessor()
