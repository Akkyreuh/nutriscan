# NutriScan

Application Streamlit d'analyse nutritionnelle avec IA.

## Installation

### Prérequis
- Python 3.11+
- [Ollama](https://ollama.ai/) (pour l'IA locale)

### Étapes

```bash
# 1. Cloner le projet
git clone <repo-url>
cd nutriscan

# 2. Créer l'environnement virtuel
python -m venv venv

# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Installer les dépendances
pip install -e .

# 4. Configurer l'environnement
cp .env.example .env

# 5. Installer les modèles Ollama
ollama pull mistral
ollama pull phi3

# 6. Lancer l'application
streamlit run app.py
```

L'application sera accessible sur `http://localhost:8501`

## Configuration

Le fichier `.env` contient la configuration :

```env
OLLAMA_API_BASE=http://localhost:11434
DEFAULT_MODEL=ollama/mistral
FALLBACK_MODEL=ollama/phi3
```

## Fonctionnalités

- **Recherche** : Rechercher des produits alimentaires via OpenFoodFacts
- **Fiche produit** : Nutri-Score, NOVA, valeurs nutritionnelles, graphiques
- **Alternatives** : Recommandations de produits plus sains
- **Comparateur** : Comparer jusqu'à 4 produits
- **Chatbot** : Poser des questions nutrition à NutriBot

## Technologies

- Streamlit
- Plotly
- LiteLLM (Mistral, Phi-3 via Ollama)
- OpenFoodFacts API

## Structure

```
nutriscan/
├── app.py              # Application principale
├── config/             # Configuration
├── src/
│   ├── ai/             # LLM, chatbot, prompts
│   └── data/           # API OpenFoodFacts, cache
└── ui/                 # Styles CSS
```
