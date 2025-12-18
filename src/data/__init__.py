"""Data module - OpenFoodFacts client, nutrition processing, and caching."""

from .cache_manager import CacheManager, cache_manager
from .openfoodfacts_client import OpenFoodFactsClient, Product, off_client
from .nutrition_processor import NutritionProcessor, nutrition_processor

__all__ = [
    "CacheManager",
    "cache_manager",
    "OpenFoodFactsClient",
    "Product",
    "off_client",
    "NutritionProcessor",
    "nutrition_processor",
]
