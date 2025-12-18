"""
Graphiques Plotly pour la visualisation nutritionnelle.

Inclut: pie charts, gauges, radar charts, barres horizontales.
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings


class NutritionCharts:
    """
    Collection de graphiques pour l'analyse nutritionnelle.

    Tous les graphiques sont générés avec Plotly pour l'interactivité.
    """

    # Couleurs par défaut
    COLORS = {
        "proteins": "#3498db",
        "carbs": "#e74c3c",
        "fat": "#f39c12",
        "fiber": "#27ae60",
        "sugar": "#e91e63",
        "salt": "#9c27b0",
        "saturated_fat": "#ff5722",
    }

    @staticmethod
    def create_macros_pie(
        proteins: float,
        carbohydrates: float,
        fat: float,
        title: str = "Répartition des macronutriments"
    ) -> go.Figure:
        """
        Crée un pie chart des macronutriments.

        Args:
            proteins: Protéines en g/100g.
            carbohydrates: Glucides en g/100g.
            fat: Lipides en g/100g.
            title: Titre du graphique.

        Returns:
            Figure Plotly.
        """
        # Calculer les calories
        protein_cal = proteins * 4
        carbs_cal = carbohydrates * 4
        fat_cal = fat * 9
        total = protein_cal + carbs_cal + fat_cal

        if total == 0:
            # Graphique vide
            fig = go.Figure()
            fig.add_annotation(
                text="Données non disponibles",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=16)
            )
            return fig

        labels = ["Protéines", "Glucides", "Lipides"]
        values = [protein_cal, carbs_cal, fat_cal]
        colors = ["#3498db", "#e74c3c", "#f39c12"]

        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            hole=0.4,
            marker_colors=colors,
            textinfo="label+percent",
            textposition="outside",
            hovertemplate="<b>%{label}</b><br>%{value:.0f} kcal<br>%{percent}<extra></extra>"
        )])

        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=16)),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
            margin=dict(t=60, b=60, l=20, r=20),
            height=350,
        )

        # Annotation centrale
        fig.add_annotation(
            text=f"{total:.0f}<br>kcal",
            x=0.5, y=0.5,
            font=dict(size=14, color="#333"),
            showarrow=False
        )

        return fig

    @staticmethod
    def create_nutriscore_gauge(
        grade: str,
        title: str = "Nutri-Score"
    ) -> go.Figure:
        """
        Crée une jauge Nutri-Score.

        Args:
            grade: Grade Nutri-Score (a-e).
            title: Titre du graphique.

        Returns:
            Figure Plotly.
        """
        # Mapping grade -> valeur
        grade_values = {"a": 90, "b": 70, "c": 50, "d": 30, "e": 10, "unknown": 0}
        value = grade_values.get(grade.lower(), 0)

        # Couleurs officielles
        colors = settings.NUTRISCORE_COLORS
        grade_color = colors.get(grade.lower(), colors["unknown"])

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=value,
            number={"suffix": "", "font": {"size": 1, "color": "white"}},  # Cacher le nombre
            title={"text": title, "font": {"size": 16}},
            gauge={
                "axis": {"range": [0, 100], "visible": False},
                "bar": {"color": grade_color, "thickness": 0.8},
                "bgcolor": "#f0f0f0",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 20], "color": colors["e"]},
                    {"range": [20, 40], "color": colors["d"]},
                    {"range": [40, 60], "color": colors["c"]},
                    {"range": [60, 80], "color": colors["b"]},
                    {"range": [80, 100], "color": colors["a"]},
                ],
            }
        ))

        # Ajouter le grade au centre
        fig.add_annotation(
            text=f"<b>{grade.upper()}</b>",
            x=0.5, y=0.25,
            font=dict(size=48, color=grade_color),
            showarrow=False
        )

        fig.update_layout(
            height=250,
            margin=dict(t=60, b=20, l=30, r=30),
        )

        return fig

    @staticmethod
    def create_nova_gauge(
        nova_group: int,
        title: str = "Groupe NOVA"
    ) -> go.Figure:
        """
        Crée une jauge NOVA.

        Args:
            nova_group: Groupe NOVA (1-4).
            title: Titre du graphique.

        Returns:
            Figure Plotly.
        """
        # Mapping NOVA -> valeur (inversé car 1 = meilleur)
        nova_values = {1: 90, 2: 70, 3: 40, 4: 15, 0: 0}
        value = nova_values.get(nova_group, 0)

        colors = settings.NOVA_COLORS
        nova_color = colors.get(nova_group, colors[0])

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=value,
            number={"suffix": "", "font": {"size": 1, "color": "white"}},
            title={"text": title, "font": {"size": 16}},
            gauge={
                "axis": {"range": [0, 100], "visible": False},
                "bar": {"color": nova_color, "thickness": 0.8},
                "bgcolor": "#f0f0f0",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 25], "color": colors[4]},
                    {"range": [25, 50], "color": colors[3]},
                    {"range": [50, 75], "color": colors[2]},
                    {"range": [75, 100], "color": colors[1]},
                ],
            }
        ))

        # Ajouter le groupe au centre
        display_text = str(nova_group) if nova_group > 0 else "?"
        fig.add_annotation(
            text=f"<b>{display_text}</b>",
            x=0.5, y=0.25,
            font=dict(size=48, color=nova_color),
            showarrow=False
        )

        fig.update_layout(
            height=250,
            margin=dict(t=60, b=20, l=30, r=30),
        )

        return fig

    @staticmethod
    def create_nutrients_bars(
        sugars: float,
        salt: float,
        fat: float,
        saturated_fat: float,
        fiber: float,
        title: str = "Nutriments clés (pour 100g)"
    ) -> go.Figure:
        """
        Crée un graphique en barres horizontales des nutriments.

        Args:
            sugars: Sucres en g.
            salt: Sel en g.
            fat: Matières grasses en g.
            saturated_fat: Graisses saturées en g.
            fiber: Fibres en g.
            title: Titre du graphique.

        Returns:
            Figure Plotly.
        """
        # Seuils recommandés (pour 100g)
        thresholds = settings.NUTRITION_THRESHOLDS

        nutrients = ["Fibres", "Graisses sat.", "Matières grasses", "Sel", "Sucres"]
        values = [fiber, saturated_fat, fat, salt, sugars]
        
        # Déterminer les couleurs selon les seuils
        colors = []
        for nutrient, value in zip(
            ["fiber", "saturated_fat", "fat", "salt", "sugar"],
            values
        ):
            thresh = thresholds.get(nutrient, {})
            low = thresh.get("low", 0)
            medium = thresh.get("medium", float("inf"))

            if nutrient == "fiber":
                # Inversé pour les fibres (plus = mieux)
                if value >= medium:
                    colors.append("#27ae60")  # Vert
                elif value >= low:
                    colors.append("#f39c12")  # Orange
                else:
                    colors.append("#e74c3c")  # Rouge
            else:
                if value <= low:
                    colors.append("#27ae60")  # Vert
                elif value <= medium:
                    colors.append("#f39c12")  # Orange
                else:
                    colors.append("#e74c3c")  # Rouge

        fig = go.Figure(go.Bar(
            y=nutrients,
            x=values,
            orientation="h",
            marker_color=colors,
            text=[f"{v:.1f}g" for v in values],
            textposition="outside",
            hovertemplate="<b>%{y}</b>: %{x:.1f}g<extra></extra>"
        ))

        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=16)),
            xaxis_title="Grammes",
            yaxis_title="",
            height=300,
            margin=dict(t=60, b=40, l=100, r=60),
            showlegend=False,
        )

        return fig

    @staticmethod
    def create_radar_comparison(
        products: List[Dict],
        title: str = "Comparaison nutritionnelle"
    ) -> go.Figure:
        """
        Crée un radar chart comparatif sur 5 axes.

        Args:
            products: Liste de dicts avec name et valeurs nutritionnelles.
            title: Titre du graphique.

        Returns:
            Figure Plotly.
        """
        if not products:
            fig = go.Figure()
            fig.add_annotation(
                text="Aucun produit à comparer",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            return fig

        # Axes du radar
        categories = ["Protéines", "Fibres", "Sucres (inv.)", "Sel (inv.)", "Graisses sat. (inv.)"]

        # Normaliser les valeurs (0-100)
        # Pour sucres, sel, graisses sat.: inversé (moins = mieux)
        def normalize(value: float, max_val: float, invert: bool = False) -> float:
            if max_val == 0:
                return 50
            normalized = min(100, (value / max_val) * 100)
            return 100 - normalized if invert else normalized

        colors = px.colors.qualitative.Set2

        fig = go.Figure()

        for i, product in enumerate(products):
            values = [
                normalize(product.get("proteins", 0), 30),  # Max 30g protéines
                normalize(product.get("fiber", 0), 10),  # Max 10g fibres
                normalize(product.get("sugars", 0), 50, invert=True),  # Inversé
                normalize(product.get("salt", 0), 5, invert=True),  # Inversé
                normalize(product.get("saturated_fat", 0), 20, invert=True),  # Inversé
            ]
            # Fermer le radar
            values.append(values[0])
            cats = categories + [categories[0]]

            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=cats,
                fill="toself",
                name=product.get("name", f"Produit {i+1}")[:30],
                line_color=colors[i % len(colors)],
                opacity=0.7,
            ))

        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    showticklabels=False,
                )
            ),
            title=dict(text=title, x=0.5, font=dict(size=16)),
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.3,
                xanchor="center",
                x=0.5
            ),
            height=450,
            margin=dict(t=80, b=80, l=80, r=80),
        )

        return fig

    @staticmethod
    def create_daily_value_bars(
        nutrients: Dict[str, float],
        title: str = "% des Apports Journaliers Recommandés"
    ) -> go.Figure:
        """
        Crée un graphique des % AJR.

        Args:
            nutrients: Dict {nutriment: valeur pour 100g}.
            title: Titre du graphique.

        Returns:
            Figure Plotly.
        """
        daily_values = settings.DAILY_VALUES

        labels = []
        percentages = []
        colors = []

        nutrient_names = {
            "energy_kcal": "Énergie",
            "fat": "Matières grasses",
            "saturated_fat": "Graisses sat.",
            "carbohydrates": "Glucides",
            "sugars": "Sucres",
            "fiber": "Fibres",
            "proteins": "Protéines",
            "salt": "Sel",
        }

        for key, name in nutrient_names.items():
            if key in nutrients and key in daily_values:
                value = nutrients[key]
                dv = daily_values[key]
                pct = (value / dv) * 100 if dv > 0 else 0

                labels.append(name)
                percentages.append(min(pct, 150))  # Cap à 150%

                # Couleur selon le %
                if pct <= 15:
                    colors.append("#27ae60")
                elif pct <= 30:
                    colors.append("#f39c12")
                else:
                    colors.append("#e74c3c")

        fig = go.Figure(go.Bar(
            x=labels,
            y=percentages,
            marker_color=colors,
            text=[f"{p:.0f}%" for p in percentages],
            textposition="outside",
            hovertemplate="<b>%{x}</b>: %{y:.1f}% AJR<extra></extra>"
        ))

        # Ligne de référence à 100%
        fig.add_hline(
            y=100,
            line_dash="dash",
            line_color="gray",
            annotation_text="100% AJR",
            annotation_position="right"
        )

        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=16)),
            yaxis_title="% AJR",
            xaxis_title="",
            height=350,
            margin=dict(t=60, b=60, l=60, r=60),
            showlegend=False,
        )

        return fig

    @staticmethod
    def create_nutriscore_distribution(
        scores: List[str],
        title: str = "Distribution des Nutri-Scores"
    ) -> go.Figure:
        """
        Crée un histogramme de distribution des Nutri-Scores.

        Args:
            scores: Liste des grades (a, b, c, d, e).
            title: Titre du graphique.

        Returns:
            Figure Plotly.
        """
        # Compter les occurrences
        counts = {"A": 0, "B": 0, "C": 0, "D": 0, "E": 0}
        for score in scores:
            grade = score.upper()
            if grade in counts:
                counts[grade] += 1

        colors = [
            settings.NUTRISCORE_COLORS["a"],
            settings.NUTRISCORE_COLORS["b"],
            settings.NUTRISCORE_COLORS["c"],
            settings.NUTRISCORE_COLORS["d"],
            settings.NUTRISCORE_COLORS["e"],
        ]

        fig = go.Figure(go.Bar(
            x=list(counts.keys()),
            y=list(counts.values()),
            marker_color=colors,
            text=list(counts.values()),
            textposition="outside",
        ))

        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=16)),
            xaxis_title="Nutri-Score",
            yaxis_title="Nombre de produits",
            height=300,
            margin=dict(t=60, b=40, l=60, r=40),
        )

        return fig
