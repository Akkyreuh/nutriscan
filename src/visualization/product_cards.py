"""
Composants de cartes produits pour Streamlit.

Génère du HTML/CSS pour afficher les produits de manière attractive.
"""

from typing import Optional, List, Dict

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings


class ProductCard:
    """
    Générateur de cartes produits HTML pour Streamlit.

    Crée des composants visuels pour afficher les informations produits.
    """

    @staticmethod
    def get_nutriscore_badge(grade: str, size: str = "medium") -> str:
        """
        Génère un badge Nutri-Score HTML.

        Args:
            grade: Grade Nutri-Score (a-e).
            size: Taille (small, medium, large).

        Returns:
            HTML du badge.
        """
        colors = settings.NUTRISCORE_COLORS
        color = colors.get(grade.lower(), colors["unknown"])

        sizes = {
            "small": ("24px", "14px"),
            "medium": ("40px", "20px"),
            "large": ("60px", "32px"),
        }
        height, font_size = sizes.get(size, sizes["medium"])

        return f"""
        <div style="
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background-color: {color};
            color: white;
            font-weight: bold;
            font-size: {font_size};
            width: {height};
            height: {height};
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        ">
            {grade.upper()}
        </div>
        """

    @staticmethod
    def get_nova_badge(nova_group: int, size: str = "medium") -> str:
        """
        Génère un badge NOVA HTML.

        Args:
            nova_group: Groupe NOVA (1-4).
            size: Taille (small, medium, large).

        Returns:
            HTML du badge.
        """
        colors = settings.NOVA_COLORS
        color = colors.get(nova_group, colors[0])

        sizes = {
            "small": ("24px", "14px"),
            "medium": ("40px", "20px"),
            "large": ("60px", "32px"),
        }
        height, font_size = sizes.get(size, sizes["medium"])

        display = str(nova_group) if nova_group > 0 else "?"

        return f"""
        <div style="
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background-color: {color};
            color: white;
            font-weight: bold;
            font-size: {font_size};
            width: {height};
            height: {height};
            border-radius: 50%;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        ">
            {display}
        </div>
        """

    @staticmethod
    def create_product_card(
        name: str,
        brands: str = "",
        image_url: str = "",
        nutriscore: str = "unknown",
        nova: int = 0,
        show_details: bool = True
    ) -> str:
        """
        Crée une carte produit complète.

        Args:
            name: Nom du produit.
            brands: Marque(s).
            image_url: URL de l'image.
            nutriscore: Grade Nutri-Score.
            nova: Groupe NOVA.
            show_details: Afficher les détails.

        Returns:
            HTML de la carte.
        """
        # Image par défaut si non disponible
        if not image_url:
            image_url = "https://via.placeholder.com/150x150?text=No+Image"

        nutriscore_badge = ProductCard.get_nutriscore_badge(nutriscore, "medium")
        nova_badge = ProductCard.get_nova_badge(nova, "medium")

        return f"""
        <div style="
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            padding: 16px;
            margin: 8px 0;
            transition: transform 0.2s, box-shadow 0.2s;
        ">
            <div style="display: flex; gap: 16px;">
                <img src="{image_url}" 
                     style="width: 100px; height: 100px; object-fit: contain; border-radius: 8px; background: #f5f5f5;"
                     onerror="this.src='https://via.placeholder.com/100x100?text=No+Image'">
                <div style="flex: 1;">
                    <h3 style="margin: 0 0 4px 0; font-size: 16px; color: #333;">{name}</h3>
                    <p style="margin: 0 0 12px 0; font-size: 14px; color: #666;">{brands or 'Marque non spécifiée'}</p>
                    <div style="display: flex; gap: 12px; align-items: center;">
                        <div style="text-align: center;">
                            <div style="font-size: 10px; color: #888; margin-bottom: 4px;">Nutri-Score</div>
                            {nutriscore_badge}
                        </div>
                        <div style="text-align: center;">
                            <div style="font-size: 10px; color: #888; margin-bottom: 4px;">NOVA</div>
                            {nova_badge}
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """

    @staticmethod
    def create_mini_card(
        name: str,
        nutriscore: str = "unknown",
        nova: int = 0,
        image_url: str = ""
    ) -> str:
        """
        Crée une mini carte produit.

        Args:
            name: Nom du produit.
            nutriscore: Grade Nutri-Score.
            nova: Groupe NOVA.
            image_url: URL de l'image.

        Returns:
            HTML de la mini carte.
        """
        if not image_url:
            image_url = "https://via.placeholder.com/60x60?text=?"

        nutriscore_badge = ProductCard.get_nutriscore_badge(nutriscore, "small")
        nova_badge = ProductCard.get_nova_badge(nova, "small")

        return f"""
        <div style="
            display: flex;
            align-items: center;
            gap: 12px;
            background: #f8f9fa;
            border-radius: 8px;
            padding: 8px 12px;
            margin: 4px 0;
        ">
            <img src="{image_url}" 
                 style="width: 40px; height: 40px; object-fit: contain; border-radius: 4px;"
                 onerror="this.src='https://via.placeholder.com/40x40?text=?'">
            <div style="flex: 1; min-width: 0;">
                <div style="font-size: 13px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                    {name}
                </div>
            </div>
            <div style="display: flex; gap: 6px;">
                {nutriscore_badge}
                {nova_badge}
            </div>
        </div>
        """

    @staticmethod
    def create_comparison_header(products: List[Dict]) -> str:
        """
        Crée un header de comparaison.

        Args:
            products: Liste de produits à comparer.

        Returns:
            HTML du header.
        """
        cards_html = ""
        for p in products:
            cards_html += f"""
            <div style="flex: 1; text-align: center; padding: 12px;">
                <img src="{p.get('image_url', '')}" 
                     style="width: 80px; height: 80px; object-fit: contain; margin-bottom: 8px;"
                     onerror="this.src='https://via.placeholder.com/80x80?text=?'">
                <div style="font-weight: 600; font-size: 14px; margin-bottom: 4px;">
                    {p.get('name', 'Produit')[:25]}
                </div>
                <div style="font-size: 12px; color: #666;">
                    {p.get('brands', '')}
                </div>
            </div>
            """

        return f"""
        <div style="
            display: flex;
            background: white;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            margin-bottom: 16px;
        ">
            {cards_html}
        </div>
        """

    @staticmethod
    def create_alert_badge(
        message: str,
        level: str = "medium"
    ) -> str:
        """
        Crée un badge d'alerte.

        Args:
            message: Message de l'alerte.
            level: Niveau (low, medium, high).

        Returns:
            HTML du badge.
        """
        colors = {
            "low": ("#27ae60", "#e8f5e9"),
            "medium": ("#f39c12", "#fff3e0"),
            "high": ("#e74c3c", "#ffebee"),
        }
        text_color, bg_color = colors.get(level, colors["medium"])

        return f"""
        <span style="
            display: inline-block;
            background: {bg_color};
            color: {text_color};
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 500;
            margin: 2px;
        ">
            {message}
        </span>
        """

    @staticmethod
    def create_nutrient_row(
        name: str,
        value: float,
        unit: str = "g",
        daily_pct: Optional[float] = None,
        level: str = "medium"
    ) -> str:
        """
        Crée une ligne de tableau nutritionnel.

        Args:
            name: Nom du nutriment.
            value: Valeur.
            unit: Unité.
            daily_pct: % des AJR.
            level: Niveau (low, medium, high).

        Returns:
            HTML de la ligne.
        """
        colors = {
            "low": "#27ae60",
            "medium": "#f39c12",
            "high": "#e74c3c",
        }
        color = colors.get(level, colors["medium"])

        daily_html = ""
        if daily_pct is not None:
            daily_html = f'<span style="color: #888; font-size: 12px;">({daily_pct:.0f}% AJR)</span>'

        return f"""
        <div style="
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 0;
            border-bottom: 1px solid #eee;
        ">
            <span style="font-weight: 500;">{name}</span>
            <div>
                <span style="color: {color}; font-weight: 600;">{value:.1f} {unit}</span>
                {daily_html}
            </div>
        </div>
        """

    @staticmethod
    def create_feature_card(
        icon: str,
        title: str,
        description: str,
        color: str = "#3498db"
    ) -> str:
        """
        Crée une carte de fonctionnalité pour la page d'accueil.

        Args:
            icon: Emoji ou icône.
            title: Titre de la fonctionnalité.
            description: Description.
            color: Couleur d'accent.

        Returns:
            HTML de la carte.
        """
        return f"""
        <div style="
            background: white;
            border-radius: 16px;
            padding: 24px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            transition: transform 0.2s, box-shadow 0.2s;
            height: 100%;
        ">
            <div style="
                font-size: 48px;
                margin-bottom: 16px;
            ">
                {icon}
            </div>
            <h3 style="
                margin: 0 0 8px 0;
                color: {color};
                font-size: 18px;
            ">
                {title}
            </h3>
            <p style="
                margin: 0;
                color: #666;
                font-size: 14px;
                line-height: 1.5;
            ">
                {description}
            </p>
        </div>
        """
