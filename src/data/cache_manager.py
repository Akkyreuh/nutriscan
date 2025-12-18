"""
Gestionnaire de cache pour les données OpenFoodFacts.

Implémente un cache fichier JSON avec expiration configurable (48h par défaut).
"""

import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings


class CacheManager:
    """
    Gestionnaire de cache intelligent avec expiration configurable.
    
    Attributes:
        cache_dir: Répertoire de stockage du cache.
        expiry_hours: Durée de validité des entrées en heures.
    """

    def __init__(
        self,
        cache_dir: Optional[Path] = None,
        expiry_hours: Optional[int] = None
    ):
        """
        Initialise le gestionnaire de cache.

        Args:
            cache_dir: Répertoire du cache (défaut: settings.cache_path).
            expiry_hours: Durée de validité en heures (défaut: settings.cache_expiry_hours).
        """
        self.cache_dir = cache_dir or settings.cache_path
        self.expiry_hours = expiry_hours or settings.cache_expiry_hours
        self._ensure_cache_dir()

    def _ensure_cache_dir(self) -> None:
        """Crée le répertoire de cache s'il n'existe pas."""
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _generate_key(self, prefix: str, identifier: str) -> str:
        """
        Génère une clé de cache unique.

        Args:
            prefix: Préfixe de la clé (ex: 'product', 'search').
            identifier: Identifiant unique.

        Returns:
            Clé de cache hashée.
        """
        raw_key = f"{prefix}:{identifier}"
        hash_key = hashlib.md5(raw_key.encode()).hexdigest()[:16]
        return f"{prefix}_{hash_key}"

    def _get_cache_path(self, key: str) -> Path:
        """Retourne le chemin du fichier cache."""
        return self.cache_dir / f"{key}.json"

    def get(self, prefix: str, identifier: str) -> Optional[Any]:
        """
        Récupère une valeur du cache.

        Args:
            prefix: Préfixe de la clé.
            identifier: Identifiant unique.

        Returns:
            Valeur cachée ou None si expirée/inexistante.
        """
        key = self._generate_key(prefix, identifier)
        cache_path = self._get_cache_path(key)

        if not cache_path.exists():
            return None

        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cached = json.load(f)

            # Vérifier l'expiration
            cached_at = datetime.fromisoformat(cached.get("_cached_at", ""))
            if datetime.now() - cached_at > timedelta(hours=self.expiry_hours):
                # Cache expiré, supprimer le fichier
                cache_path.unlink(missing_ok=True)
                return None

            return cached.get("data")

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # Fichier corrompu, le supprimer
            cache_path.unlink(missing_ok=True)
            return None

    def set(self, prefix: str, identifier: str, value: Any) -> bool:
        """
        Stocke une valeur dans le cache.

        Args:
            prefix: Préfixe de la clé.
            identifier: Identifiant unique.
            value: Valeur à cacher.

        Returns:
            True si succès, False sinon.
        """
        key = self._generate_key(prefix, identifier)
        cache_path = self._get_cache_path(key)

        try:
            cached_data = {
                "_cached_at": datetime.now().isoformat(),
                "_prefix": prefix,
                "data": value
            }

            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(cached_data, f, ensure_ascii=False, indent=2)

            return True

        except (IOError, TypeError) as e:
            return False

    def delete(self, prefix: str, identifier: str) -> bool:
        """
        Supprime une entrée du cache.

        Args:
            prefix: Préfixe de la clé.
            identifier: Identifiant unique.

        Returns:
            True si supprimé, False sinon.
        """
        key = self._generate_key(prefix, identifier)
        cache_path = self._get_cache_path(key)

        try:
            cache_path.unlink(missing_ok=True)
            return True
        except Exception:
            return False

    def clear(self, prefix: Optional[str] = None) -> int:
        """
        Vide le cache.

        Args:
            prefix: Si spécifié, ne supprime que les entrées avec ce préfixe.

        Returns:
            Nombre d'entrées supprimées.
        """
        count = 0
        
        try:
            for cache_file in self.cache_dir.glob("*.json"):
                if prefix is None or cache_file.stem.startswith(f"{prefix}_"):
                    cache_file.unlink()
                    count += 1
        except Exception:
            pass

        return count

    def cleanup_expired(self) -> int:
        """
        Supprime les entrées expirées.

        Returns:
            Nombre d'entrées supprimées.
        """
        count = 0
        
        try:
            for cache_file in self.cache_dir.glob("*.json"):
                try:
                    with open(cache_file, "r", encoding="utf-8") as f:
                        cached = json.load(f)
                    
                    cached_at = datetime.fromisoformat(cached.get("_cached_at", ""))
                    if datetime.now() - cached_at > timedelta(hours=self.expiry_hours):
                        cache_file.unlink()
                        count += 1
                except Exception:
                    # Fichier corrompu, le supprimer
                    cache_file.unlink(missing_ok=True)
                    count += 1
        except Exception:
            pass

        return count

    def get_stats(self) -> dict:
        """
        Retourne les statistiques du cache.

        Returns:
            Dictionnaire avec les statistiques.
        """
        total_files = 0
        total_size = 0
        expired_count = 0

        try:
            for cache_file in self.cache_dir.glob("*.json"):
                total_files += 1
                total_size += cache_file.stat().st_size

                try:
                    with open(cache_file, "r", encoding="utf-8") as f:
                        cached = json.load(f)
                    cached_at = datetime.fromisoformat(cached.get("_cached_at", ""))
                    if datetime.now() - cached_at > timedelta(hours=self.expiry_hours):
                        expired_count += 1
                except Exception:
                    expired_count += 1
        except Exception:
            pass

        return {
            "total_entries": total_files,
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "expired_entries": expired_count,
            "cache_dir": str(self.cache_dir),
            "expiry_hours": self.expiry_hours,
        }


# Instance singleton
cache_manager = CacheManager()
