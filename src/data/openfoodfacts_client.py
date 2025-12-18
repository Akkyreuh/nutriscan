"""
Client pour l'API OpenFoodFacts.

Fournit des méthodes pour rechercher et récupérer des produits
avec mise en cache automatique.
"""

import requests
from dataclasses import dataclass, field
from typing import Any, Optional, List
from difflib import SequenceMatcher

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings
from .cache_manager import cache_manager


@dataclass
class Product:
    """
    Représentation d'un produit alimentaire.

    Attributes:
        code: Code-barres du produit.
        name: Nom du produit.
        brands: Marque(s) du produit.
        image_url: URL de l'image principale.
        categories: Liste des catégories.
        ingredients_text: Liste des ingrédients.
        allergens: Liste des allergènes.
        additives: Liste des additifs.
        nutriscore_grade: Grade Nutri-Score (a-e).
        nova_group: Groupe NOVA (1-4).
        nutriments: Dictionnaire des valeurs nutritionnelles.
    """

    code: str
    name: str
    brands: str = ""
    image_url: str = ""
    image_small_url: str = ""
    categories: List[str] = field(default_factory=list)
    categories_tags: List[str] = field(default_factory=list)
    ingredients_text: str = ""
    allergens: List[str] = field(default_factory=list)
    additives: List[str] = field(default_factory=list)
    nutriscore_grade: str = "unknown"
    nova_group: int = 0
    ecoscore_grade: str = "unknown"
    nutriments: dict = field(default_factory=dict)
    quantity: str = ""
    serving_size: str = ""
    raw_data: dict = field(default_factory=dict)

    @classmethod
    def from_api_response(cls, data: dict) -> "Product":
        """
        Crée un Product à partir de la réponse API.

        Args:
            data: Données brutes de l'API.

        Returns:
            Instance de Product.
        """
        product = data.get("product", data)

        # Extraction des catégories
        categories_raw = product.get("categories_tags", [])
        categories = [
            c.replace("en:", "").replace("fr:", "").replace("-", " ").title()
            for c in categories_raw[:5]
        ]

        # Extraction des allergènes
        allergens_raw = product.get("allergens_tags", [])
        allergens = [
            a.replace("en:", "").replace("fr:", "").replace("-", " ").title()
            for a in allergens_raw
        ]

        # Extraction des additifs
        additives_raw = product.get("additives_tags", [])
        additives = [
            a.replace("en:", "").replace("fr:", "").upper()
            for a in additives_raw
        ]

        # Nutriments
        nutriments = product.get("nutriments", {})

        return cls(
            code=str(product.get("code", "")),
            name=product.get("product_name", product.get("product_name_fr", "Produit inconnu")),
            brands=product.get("brands", ""),
            image_url=product.get("image_url", ""),
            image_small_url=product.get("image_small_url", ""),
            categories=categories,
            categories_tags=product.get("categories_tags", []),
            ingredients_text=product.get(
                "ingredients_text",
                product.get("ingredients_text_fr", "")
            ),
            allergens=allergens,
            additives=additives,
            nutriscore_grade=product.get("nutriscore_grade", "unknown"),
            nova_group=int(product.get("nova_group", 0) or 0),
            ecoscore_grade=product.get("ecoscore_grade", "unknown"),
            nutriments=nutriments,
            quantity=product.get("quantity", ""),
            serving_size=product.get("serving_size", ""),
            raw_data=product,
        )

    def get_nutriment(self, key: str, default: float = 0.0) -> float:
        """
        Récupère une valeur nutritionnelle pour 100g.

        Args:
            key: Clé du nutriment.
            default: Valeur par défaut.

        Returns:
            Valeur du nutriment.
        """
        # Essayer avec _100g d'abord
        value = self.nutriments.get(f"{key}_100g")
        if value is None:
            value = self.nutriments.get(key, default)
        
        try:
            return float(value) if value is not None else default
        except (ValueError, TypeError):
            return default

    @property
    def energy_kcal(self) -> float:
        """Énergie en kcal pour 100g."""
        return self.get_nutriment("energy-kcal", self.get_nutriment("energy_kcal"))

    @property
    def fat(self) -> float:
        """Matières grasses pour 100g."""
        return self.get_nutriment("fat")

    @property
    def saturated_fat(self) -> float:
        """Acides gras saturés pour 100g."""
        return self.get_nutriment("saturated-fat", self.get_nutriment("saturated_fat"))

    @property
    def carbohydrates(self) -> float:
        """Glucides pour 100g."""
        return self.get_nutriment("carbohydrates")

    @property
    def sugars(self) -> float:
        """Sucres pour 100g."""
        return self.get_nutriment("sugars")

    @property
    def fiber(self) -> float:
        """Fibres pour 100g."""
        return self.get_nutriment("fiber")

    @property
    def proteins(self) -> float:
        """Protéines pour 100g."""
        return self.get_nutriment("proteins")

    @property
    def salt(self) -> float:
        """Sel pour 100g."""
        return self.get_nutriment("salt")

    @property
    def sodium(self) -> float:
        """Sodium pour 100g."""
        sodium = self.get_nutriment("sodium")
        if sodium == 0:
            # Calculer depuis le sel
            return self.salt / 2.5
        return sodium

    def to_dict(self) -> dict:
        """Convertit en dictionnaire pour l'affichage."""
        return {
            "code": self.code,
            "name": self.name,
            "brands": self.brands,
            "image_url": self.image_url,
            "categories": self.categories,
            "ingredients_text": self.ingredients_text,
            "allergens": self.allergens,
            "additives": self.additives,
            "nutriscore_grade": self.nutriscore_grade,
            "nova_group": self.nova_group,
            "nutriments": {
                "energy_kcal": self.energy_kcal,
                "fat": self.fat,
                "saturated_fat": self.saturated_fat,
                "carbohydrates": self.carbohydrates,
                "sugars": self.sugars,
                "fiber": self.fiber,
                "proteins": self.proteins,
                "salt": self.salt,
            }
        }


class OpenFoodFactsClient:
    """
    Client pour interagir avec l'API OpenFoodFacts.

    Attributes:
        base_url: URL de base de l'API.
        use_cache: Activer/désactiver le cache.
    """

    def __init__(self, use_cache: bool = True):
        """
        Initialise le client.

        Args:
            use_cache: Activer le cache (défaut: True).
        """
        self.base_url = settings.openfoodfacts_api_url.rstrip("/")
        self.search_url = "https://world.openfoodfacts.org/cgi/search.pl"
        self.use_cache = use_cache
        self.headers = {
            "User-Agent": settings.openfoodfacts_user_agent,
            "Accept": "application/json",
        }
        self.timeout = 10

    def _make_request(
        self,
        url: str,
        params: Optional[dict] = None
    ) -> Optional[dict]:
        """
        Effectue une requête HTTP GET.

        Args:
            url: URL complète.
            params: Paramètres de requête.

        Returns:
            Réponse JSON ou None en cas d'erreur.
        """
        try:
            response = requests.get(
                url,
                params=params,
                headers=self.headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            if settings.debug:
                print(f"Erreur API OpenFoodFacts: {e}")
            return None

    def get_product(self, barcode: str) -> Optional[Product]:
        """
        Récupère un produit par son code-barres.

        Args:
            barcode: Code-barres du produit.

        Returns:
            Product ou None si non trouvé.
        """
        barcode = str(barcode).strip()

        # Vérifier le cache
        if self.use_cache:
            cached = cache_manager.get("product", barcode)
            if cached:
                return Product.from_api_response(cached)

        # Requête API
        url = f"{self.base_url}/product/{barcode}.json"
        data = self._make_request(url)

        if data and data.get("status") == 1:
            # Mettre en cache
            if self.use_cache:
                cache_manager.set("product", barcode, data)
            return Product.from_api_response(data)

        return None

    def search_products(
        self,
        query: str,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "unique_scans_n"
    ) -> List[Product]:
        """
        Recherche des produits par nom.

        Args:
            query: Terme de recherche.
            page: Numéro de page (défaut: 1).
            page_size: Nombre de résultats par page.
            sort_by: Critère de tri.

        Returns:
            Liste de produits.
        """
        if not query or len(query.strip()) < 2:
            return []

        cache_key = f"{query}:{page}:{page_size}"

        # Vérifier le cache
        if self.use_cache:
            cached = cache_manager.get("search", cache_key)
            if cached:
                return [Product.from_api_response(p) for p in cached]

        # Requête API
        params = {
            "search_terms": query,
            "page": page,
            "page_size": min(page_size, settings.max_search_results),
            "sort_by": sort_by,
            "json": 1,
        }

        data = self._make_request(self.search_url, params)

        if data and "products" in data:
            products_data = data["products"]
            
            # Filtrer les produits sans nom valide
            valid_products = []
            for p in products_data:
                product = Product.from_api_response(p)
                # Exclure les produits sans nom, avec nom "Produit inconnu" ou sans nutriscore
                if (product.name 
                    and product.name.lower() not in ["produit inconnu", "unknown", ""]
                    and product.nutriscore_grade not in ["unknown", "", None]
                    and len(product.name) > 2):
                    valid_products.append(product)
            
            # Mettre en cache les données brutes filtrées
            if self.use_cache and valid_products:
                cache_manager.set("search", cache_key, [p.raw_data for p in valid_products])
            
            return valid_products

        return []

    def get_suggestions(
        self,
        partial: str,
        limit: int = 10
    ) -> List[dict]:
        """
        Récupère des suggestions d'autocomplétion.

        Args:
            partial: Début du terme de recherche.
            limit: Nombre maximum de suggestions.

        Returns:
            Liste de suggestions avec score de similarité.
        """
        if len(partial) < 2:
            return []

        # Rechercher des produits
        products = self.search_products(partial, page_size=limit * 2)

        # Calculer la similarité et trier
        suggestions = []
        for p in products:
            # Score de similarité Levenshtein
            similarity = SequenceMatcher(
                None,
                partial.lower(),
                p.name.lower()
            ).ratio()

            suggestions.append({
                "code": p.code,
                "name": p.name,
                "brands": p.brands,
                "display": f"{p.name} - {p.brands}" if p.brands else p.name,
                "nutriscore": p.nutriscore_grade,
                "similarity": similarity,
            })

        # Trier par similarité décroissante
        suggestions.sort(key=lambda x: x["similarity"], reverse=True)

        return suggestions[:limit]

    def search_by_category(
        self,
        category: str,
        page: int = 1,
        page_size: int = 20
    ) -> List[Product]:
        """
        Recherche des produits par catégorie.

        Args:
            category: Nom de la catégorie.
            page: Numéro de page.
            page_size: Nombre de résultats.

        Returns:
            Liste de produits.
        """
        cache_key = f"cat:{category}:{page}:{page_size}"

        if self.use_cache:
            cached = cache_manager.get("category", cache_key)
            if cached:
                return [Product.from_api_response(p) for p in cached]

        url = f"https://world.openfoodfacts.org/category/{category}.json"
        params = {"page": page, "page_size": page_size}

        data = self._make_request(url, params)

        if data and "products" in data:
            products_data = data["products"]
            if self.use_cache:
                cache_manager.set("category", cache_key, products_data)
            return [Product.from_api_response(p) for p in products_data]

        return []

    def find_alternatives(
        self,
        product: Product,
        limit: int = 5,
        better_nutriscore: bool = True
    ) -> List[Product]:
        """
        Trouve des alternatives à un produit.

        Args:
            product: Produit de référence.
            limit: Nombre d'alternatives.
            better_nutriscore: Filtrer pour un meilleur Nutri-Score.

        Returns:
            Liste de produits alternatifs.
        """
        if not product.categories_tags:
            return []

        # Prendre la catégorie la plus spécifique
        main_category = product.categories_tags[0].replace("en:", "").replace("fr:", "")
        alternatives = self.search_by_category(main_category, page_size=30)

        # Ordre des Nutri-Scores
        nutriscore_order = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "unknown": 6}
        product_score = nutriscore_order.get(product.nutriscore_grade.lower(), 6)

        filtered = []
        for alt in alternatives:
            # Exclure le produit lui-même
            if alt.code == product.code:
                continue

            # Filtrer par Nutri-Score si demandé
            if better_nutriscore:
                alt_score = nutriscore_order.get(alt.nutriscore_grade.lower(), 6)
                if alt_score >= product_score:
                    continue

            filtered.append(alt)

            if len(filtered) >= limit:
                break

        return filtered


# Instance singleton
off_client = OpenFoodFactsClient()
