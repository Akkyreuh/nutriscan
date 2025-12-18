"""
NutriScan - Application Streamlit d'analyse nutritionnelle avec IA.

Application single-page avec onglets.
Lancez avec: streamlit run app.py
"""

import streamlit as st
import sys
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Ajouter le répertoire racine au path
ROOT_DIR = Path(__file__).parent
sys.path.insert(0, str(ROOT_DIR))

from config.settings import settings
from src.data.openfoodfacts_client import off_client, Product
from src.data.nutrition_processor import nutrition_processor
from src.data.cache_manager import cache_manager
from src.ai.llm_client import llm_client
from src.ai.product_analyzer import product_analyzer
from src.ai.recommendation_engine import recommendation_engine
from src.ai.chatbot import chatbot
from src.ai.prompts import Prompts

# Configuration de la page
st.set_page_config(
    page_title="NutriScan - Analyse Nutritionnelle IA",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS personnalisé
st.markdown("""
<style>
    .stApp {
        background-color: #f8f9fa;
    }
    .main-header {
        text-align: center;
        padding: 1rem;
        background: linear-gradient(135deg, #27ae60, #2ecc71);
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .main-header h1 {
        color: white;
        margin: 0;
    }
    .main-header p {
        color: rgba(255,255,255,0.9);
        margin: 0;
    }
    .product-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    .nutriscore-badge {
        display: inline-block;
        padding: 8px 16px;
        border-radius: 8px;
        font-weight: bold;
        color: white;
        font-size: 1.2rem;
    }
    .nutriscore-a { background-color: #038141; }
    .nutriscore-b { background-color: #85BB2F; }
    .nutriscore-c { background-color: #FECB02; color: #333; }
    .nutriscore-d { background-color: #EE8100; }
    .nutriscore-e { background-color: #E63E11; }
    .nova-1 { background-color: #038141; }
    .nova-2 { background-color: #85BB2F; }
    .nova-3 { background-color: #EE8100; }
    .nova-4 { background-color: #E63E11; }
    .ai-analysis {
        background: linear-gradient(135deg, #e3f2fd, #bbdefb);
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #2196f3;
    }
    .chat-message-user {
        background: #27ae60;
        color: white;
        padding: 10px 15px;
        border-radius: 15px 15px 5px 15px;
        margin: 5px 0;
        max-width: 80%;
        margin-left: auto;
    }
    .chat-message-assistant {
        background: white;
        padding: 10px 15px;
        border-radius: 15px 15px 15px 5px;
        margin: 5px 0;
        max-width: 80%;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    /* Popup scrollable */
    div[data-testid="stDialog"] > div {
        max-height: 80vh;
        overflow-y: auto;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🥗 NutriScan</h1>
    <p>Analysez vos produits alimentaires avec l'Intelligence Artificielle</p>
</div>
""", unsafe_allow_html=True)

# Initialiser les états de session
if "search_results" not in st.session_state:
    st.session_state.search_results = []
if "selected_product" not in st.session_state:
    st.session_state.selected_product = None
if "comparison_products" not in st.session_state:
    st.session_state.comparison_products = []
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "product_analysis" not in st.session_state:
    st.session_state.product_analysis = None

# Onglets principaux
tab1, tab2, tab3, tab4 = st.tabs(["🔍 Recherche", "⚖️ Comparateur", "💬 Chatbot", "📊 Statistiques"])

# =============================================================================
# TAB 1: RECHERCHE
# =============================================================================
with tab1:
    st.markdown("### Rechercher un produit")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        search_query = st.text_input(
            "Nom du produit ou code-barres",
            placeholder="Ex: Nutella, 3017620422003...",
            label_visibility="collapsed"
        )
    with col2:
        search_btn = st.button("🔍 Rechercher", use_container_width=True, type="primary")
    
    # Recherche
    if search_btn and search_query:
        with st.spinner("Recherche en cours..."):
            # Vérifier si c'est un code-barres
            if search_query.isdigit() and len(search_query) >= 8:
                product = off_client.get_product_by_barcode(search_query)
                if product:
                    st.session_state.search_results = [product]
                else:
                    st.error("Produit non trouvé")
                    st.session_state.search_results = []
            else:
                results = off_client.search_products(search_query, page_size=10)
                st.session_state.search_results = results
                if not results:
                    st.warning("Aucun produit trouvé")
    
    # Afficher les résultats
    if st.session_state.search_results:
        st.markdown(f"**{len(st.session_state.search_results)} résultat(s)**")
        
        for i, product in enumerate(st.session_state.search_results):
            with st.container():
                col1, col2, col3 = st.columns([1, 3, 1])
                
                with col1:
                    if product.image_url:
                        st.image(product.image_url, width=100)
                    else:
                        st.markdown("📦")
                
                with col2:
                    st.markdown(f"**{product.name}**")
                    st.caption(f"{product.brands or 'Marque inconnue'} | {product.code}")
                    
                    # Badges Nutri-Score et NOVA avec explications
                    nutri = product.nutriscore_grade or "?"
                    nova = product.nova_group or "?"
                    
                    nutri_labels = {
                        "a": "Excellent", "b": "Bon", "c": "Moyen", 
                        "d": "Médiocre", "e": "Mauvais"
                    }
                    nova_labels = {
                        1: "Non transformé", 2: "Ingrédient culinaire",
                        3: "Transformé", 4: "Ultra-transformé"
                    }
                    
                    nutri_text = nutri_labels.get(nutri.lower(), "")
                    nova_text = nova_labels.get(int(nova) if str(nova).isdigit() else 0, "")
                    
                    st.markdown(f"""
                    <span class="nutriscore-badge nutriscore-{nutri.lower()}" title="Nutri-Score: {nutri_text}">{nutri.upper()}</span>
                    <span class="nutriscore-badge nova-{nova}" style="margin-left:5px;" title="NOVA: {nova_text}">NOVA {nova}</span>
                    <br><small style="color:#666;">{nutri_text} | {nova_text}</small>
                    """, unsafe_allow_html=True)
                
                with col3:
                    if st.button("Analyser", key=f"analyze_{i}", use_container_width=True):
                        st.session_state.selected_product = product
                        st.session_state.product_analysis = None
                        st.rerun()
                    
                    if st.button("+ Comparer", key=f"compare_{i}", use_container_width=True):
                        if len(st.session_state.comparison_products) < 4:
                            if product not in st.session_state.comparison_products:
                                st.session_state.comparison_products.append(product)
                                st.success("Ajouté au comparateur!")
                        else:
                            st.warning("Maximum 4 produits")
                
                st.markdown("---")
    
    # Afficher le produit sélectionné dans une popup
    @st.dialog("📦 Fiche Produit", width="large")
    def show_product_dialog(product):
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if product.image_url:
                st.image(product.image_url, width=200)
            
            st.markdown("### Scores")
            nutri = product.nutriscore_grade or "?"
            nova = product.nova_group or "?"
            
            nutri_labels = {"a": "Excellent", "b": "Bon", "c": "Moyen", "d": "Médiocre", "e": "Mauvais"}
            nova_labels = {1: "Non transformé", 2: "Ingrédient", 3: "Transformé", 4: "Ultra-transformé"}
            
            st.markdown(f"""
            <div style="text-align:center;">
                <span class="nutriscore-badge nutriscore-{nutri.lower()}" style="font-size:1.5rem;">{nutri.upper()}</span>
                <p><small>{nutri_labels.get(nutri.lower(), '')}</small></p>
                <span class="nutriscore-badge nova-{nova}" style="font-size:1.2rem;">NOVA {nova}</span>
                <p><small>{nova_labels.get(int(nova) if str(nova).isdigit() else 0, '')}</small></p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"## {product.name}")
            st.markdown(f"**Marque:** {product.brands or 'Non renseignée'}")
            st.markdown(f"**Code-barres:** {product.code}")
            if product.categories:
                categories_str = ", ".join(product.categories[:5]) if isinstance(product.categories, list) else product.categories
                st.markdown(f"**Catégories:** {categories_str}")
            
            # Tableau nutritionnel
            st.markdown("### Valeurs nutritionnelles (pour 100g)")
            
            nutrients = product.nutriments
            if nutrients:
                nutrition_data = {
                    "Nutriment": ["Énergie", "Matières grasses", "Saturées", "Glucides", "Sucres", "Protéines", "Sel"],
                    "Valeur": [
                        f"{nutrients.get('energy-kcal_100g', 'N/A')} kcal",
                        f"{nutrients.get('fat_100g', 'N/A')} g",
                        f"{nutrients.get('saturated-fat_100g', 'N/A')} g",
                        f"{nutrients.get('carbohydrates_100g', 'N/A')} g",
                        f"{nutrients.get('sugars_100g', 'N/A')} g",
                        f"{nutrients.get('proteins_100g', 'N/A')} g",
                        f"{nutrients.get('salt_100g', 'N/A')} g"
                    ]
                }
                st.dataframe(pd.DataFrame(nutrition_data), hide_index=True, use_container_width=True)
                
                # Graphique camembert
                if nutrients.get('fat_100g') and nutrients.get('carbohydrates_100g') and nutrients.get('proteins_100g'):
                    fig = px.pie(
                        values=[
                            float(nutrients.get('fat_100g', 0) or 0),
                            float(nutrients.get('carbohydrates_100g', 0) or 0),
                            float(nutrients.get('proteins_100g', 0) or 0)
                        ],
                        names=['Lipides', 'Glucides', 'Protéines'],
                        color_discrete_sequence=['#e74c3c', '#3498db', '#2ecc71']
                    )
                    fig.update_layout(height=250, showlegend=True, margin=dict(t=20, b=20))
                    st.plotly_chart(fig, use_container_width=True)
        
        # Alternatives recommandées
        st.markdown("### Alternatives recommandées")
        if st.button("Trouver des alternatives", key="btn_find_alternatives"):
            with st.spinner("Recherche d'alternatives..."):
                try:
                    result = recommendation_engine.get_recommendations(product, limit=3)
                    if result.alternatives:
                        st.session_state.found_alternatives = result.alternatives
                    else:
                        st.info("Aucune alternative trouvée")
                except Exception as e:
                    st.error(f"Erreur: {e}")
        
        # Afficher les alternatives si disponibles
        if "found_alternatives" in st.session_state and st.session_state.found_alternatives:
            for alt in st.session_state.found_alternatives:
                st.markdown(f"**{alt.name}** - {alt.brands or ''}")
                st.caption(f"Nutri-Score: {alt.nutriscore_grade or '?'} | NOVA: {alt.nova_group or '?'}")
                st.markdown("---")
        
        # Bouton fermer
        if st.button("Fermer", use_container_width=True):
            st.session_state.selected_product = None
            st.session_state.found_alternatives = []
            st.rerun()
    
    if st.session_state.selected_product:
        show_product_dialog(st.session_state.selected_product)

# =============================================================================
# TAB 2: COMPARATEUR
# =============================================================================
with tab2:
    st.markdown("### Comparateur de produits")
    st.markdown(f"**{len(st.session_state.comparison_products)}/4 produits sélectionnés**")
    
    if st.session_state.comparison_products:
        # Bouton pour vider
        if st.button("🗑️ Vider la sélection"):
            st.session_state.comparison_products = []
            st.rerun()
        
        # Afficher les produits côte à côte
        cols = st.columns(len(st.session_state.comparison_products))
        
        for i, product in enumerate(st.session_state.comparison_products):
            with cols[i]:
                st.markdown(f"**{product.name[:30]}...**" if len(product.name) > 30 else f"**{product.name}**")
                
                if product.image_url:
                    st.image(product.image_url, width=150)
                
                nutri = product.nutriscore_grade or "?"
                nova = product.nova_group or "?"
                
                st.markdown(f"""
                <div style="text-align:center;">
                    <span class="nutriscore-badge nutriscore-{nutri.lower()}">{nutri.upper()}</span>
                    <span class="nutriscore-badge nova-{nova}">NOVA {nova}</span>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"**Marque:** {product.brands or 'N/A'}")
                
                nutrients = product.nutriments or {}
                st.markdown(f"""
                - Énergie: {nutrients.get('energy-kcal_100g', 'N/A')} kcal
                - Sucres: {nutrients.get('sugars_100g', 'N/A')} g
                - Graisses sat.: {nutrients.get('saturated-fat_100g', 'N/A')} g
                - Sel: {nutrients.get('salt_100g', 'N/A')} g
                """)
                
                if st.button("❌ Retirer", key=f"remove_{i}"):
                    st.session_state.comparison_products.pop(i)
                    st.rerun()
        
        # Graphique comparatif
        if len(st.session_state.comparison_products) >= 2:
            st.markdown("### 📊 Comparaison visuelle")
            
            # Préparer les données
            comparison_data = []
            for product in st.session_state.comparison_products:
                nutrients = product.nutriments or {}
                comparison_data.append({
                    "Produit": product.name[:20],
                    "Sucres": float(nutrients.get('sugars_100g', 0) or 0),
                    "Graisses saturées": float(nutrients.get('saturated-fat_100g', 0) or 0),
                    "Sel": float(nutrients.get('salt_100g', 0) or 0) * 10,  # x10 pour visibilité
                    "Énergie (kcal/10)": float(nutrients.get('energy-kcal_100g', 0) or 0) / 10
                })
            
            df = pd.DataFrame(comparison_data)
            
            # Graphique radar
            fig = go.Figure()
            
            categories = ['Sucres', 'Graisses saturées', 'Sel', 'Énergie (kcal/10)']
            
            for i, product in enumerate(st.session_state.comparison_products):
                values = [
                    comparison_data[i]['Sucres'],
                    comparison_data[i]['Graisses saturées'],
                    comparison_data[i]['Sel'],
                    comparison_data[i]['Énergie (kcal/10)']
                ]
                values.append(values[0])  # Fermer le radar
                
                fig.add_trace(go.Scatterpolar(
                    r=values,
                    theta=categories + [categories[0]],
                    fill='toself',
                    name=product.name[:20]
                ))
            
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True)),
                showlegend=True,
                title="Comparaison nutritionnelle (valeurs pour 100g)"
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Graphique barres
            fig_bar = px.bar(
                df,
                x="Produit",
                y=["Sucres", "Graisses saturées"],
                barmode="group",
                title="Sucres et graisses saturées (g/100g)",
                color_discrete_sequence=['#e74c3c', '#f39c12']
            )
            st.plotly_chart(fig_bar, use_container_width=True)
    
    else:
        st.info("👆 Ajoutez des produits depuis l'onglet Recherche pour les comparer")
        
        # Recherche rapide pour le comparateur
        st.markdown("### Recherche rapide")
        quick_search = st.text_input("Rechercher un produit à ajouter", key="compare_search")
        
        if quick_search:
            with st.spinner("Recherche..."):
                results = off_client.search_products(quick_search, page_size=5)
                
                for product in results:
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.markdown(f"**{product.name}** - {product.brands or ''}")
                    with col2:
                        if st.button("Ajouter", key=f"qadd_{product.code}"):
                            if len(st.session_state.comparison_products) < 4:
                                st.session_state.comparison_products.append(product)
                                st.rerun()

# =============================================================================
# TAB 3: CHATBOT
# =============================================================================
with tab3:
    st.markdown("### 💬 NutriBot - Votre assistant nutrition")
    
    # Vérifier si l'IA est disponible
    if not settings.is_ai_available():
        st.warning("⚠️ Configurez Ollama ou vos clés API dans .env pour utiliser le chatbot")
        st.markdown("""
        **Pour configurer Ollama:**
        1. Installez Ollama: https://ollama.ai/
        2. Lancez: `ollama pull mistral`
        3. L'application détectera automatiquement Ollama
        """)
    else:
        st.success("✅ IA disponible")
    
    # Afficher l'historique des messages
    for msg in st.session_state.chat_messages:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        else:
            with st.chat_message("assistant"):
                st.write(msg["content"])
    
    # Input pour nouveau message
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Votre question",
            placeholder="Ex: Quels sont les bienfaits des oméga-3 ?",
            key="chat_input",
            label_visibility="collapsed"
        )
    
    with col2:
        send_btn = st.button("Envoyer", type="primary", use_container_width=True)
    
    if send_btn and user_input:
        # Ajouter le message utilisateur
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        
        # Générer la réponse
        if settings.is_ai_available():
            with st.spinner("NutriBot réfléchit..."):
                try:
                    # Effacer l'historique interne du chatbot pour éviter les doublons
                    chatbot.reset_session("streamlit")
                    
                    # Construire les messages pour l'API directement depuis session_state
                    api_messages = [{"role": "system", "content": Prompts.format_chatbot_system("Aucun")}]
                    for msg in st.session_state.chat_messages:
                        api_messages.append({"role": msg["role"], "content": msg["content"]})
                    
                    # Appeler directement le LLM
                    response = llm_client.chat_with_history(
                        messages=api_messages,
                        use_fallback=True,
                        temperature=0.7,
                        max_tokens=300
                    )
                    
                    if response.success:
                        st.session_state.chat_messages.append({"role": "assistant", "content": response.content})
                    else:
                        st.session_state.chat_messages.append({"role": "assistant", "content": "Désolé, une erreur s'est produite."})
                except Exception as e:
                    st.session_state.chat_messages.append({
                        "role": "assistant", 
                        "content": f"Désolé, une erreur s'est produite: {str(e)}"
                    })
        else:
            st.session_state.chat_messages.append({
                "role": "assistant",
                "content": "Je ne peux pas répondre car l'IA n'est pas configurée. Veuillez configurer Ollama ou vos clés API."
            })
        
        st.rerun()
    
    # Boutons de suggestions
    st.markdown("### 💡 Suggestions")
    col1, col2, col3 = st.columns(3)
    
    suggestions = [
        "Qu'est-ce que le Nutri-Score ?",
        "Quels aliments éviter pour le diabète ?",
        "Comment lire une étiquette nutritionnelle ?"
    ]
    
    with col1:
        if st.button(suggestions[0], key="sug1"):
            st.session_state.chat_messages.append({"role": "user", "content": suggestions[0]})
            st.rerun()
    
    with col2:
        if st.button(suggestions[1], key="sug2"):
            st.session_state.chat_messages.append({"role": "user", "content": suggestions[1]})
            st.rerun()
    
    with col3:
        if st.button(suggestions[2], key="sug3"):
            st.session_state.chat_messages.append({"role": "user", "content": suggestions[2]})
            st.rerun()
    
    # Bouton pour effacer l'historique
    if st.session_state.chat_messages:
        if st.button("🗑️ Effacer la conversation"):
            st.session_state.chat_messages = []
            chatbot.reset_session("streamlit")
            st.rerun()

# =============================================================================
# TAB 4: STATISTIQUES
# =============================================================================
with tab4:
    st.markdown("### 📊 Statistiques & Insights")
    
    # Stats du cache
    col1, col2, col3 = st.columns(3)
    
    cache_stats = cache_manager.get_stats()
    
    with col1:
        st.metric("Produits en cache", cache_stats.get("total_entries", 0))
    
    with col2:
        st.metric("Taille du cache", f"{cache_stats.get('total_size_mb', 0)} MB")
    
    with col3:
        if st.button("🗑️ Vider le cache"):
            cache_manager.clear()
            st.success("Cache vidé!")
            st.rerun()
    
    st.markdown("---")
    
    # Distribution des Nutri-Scores (données de démo)
    st.markdown("### Distribution des Nutri-Scores")
    st.caption("Basé sur un échantillon de produits populaires")
    
    # Données de démonstration
    nutriscore_data = pd.DataFrame({
        "Nutri-Score": ["A", "B", "C", "D", "E"],
        "Pourcentage": [15, 25, 30, 20, 10]
    })
    
    fig_nutri = px.bar(
        nutriscore_data,
        x="Nutri-Score",
        y="Pourcentage",
        color="Nutri-Score",
        color_discrete_map={
            "A": "#038141",
            "B": "#85BB2F",
            "C": "#FECB02",
            "D": "#EE8100",
            "E": "#E63E11"
        },
        title="Répartition des Nutri-Scores"
    )
    fig_nutri.update_layout(showlegend=False)
    st.plotly_chart(fig_nutri, use_container_width=True)
    
    # Distribution NOVA
    st.markdown("### Distribution des groupes NOVA")
    
    nova_data = pd.DataFrame({
        "Groupe": ["NOVA 1\n(Non transformé)", "NOVA 2\n(Ingrédients)", "NOVA 3\n(Transformé)", "NOVA 4\n(Ultra-transformé)"],
        "Pourcentage": [10, 15, 25, 50]
    })
    
    fig_nova = px.pie(
        nova_data,
        values="Pourcentage",
        names="Groupe",
        title="Répartition des groupes NOVA",
        color_discrete_sequence=["#038141", "#85BB2F", "#EE8100", "#E63E11"]
    )
    st.plotly_chart(fig_nova, use_container_width=True)
    
    # Historique des recherches (si disponible)
    if st.session_state.search_results:
        st.markdown("### 🕐 Dernières recherches")
        for product in st.session_state.search_results[:5]:
            st.markdown(f"- {product.name} ({product.nutriscore_grade or '?'})")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#888; padding:1rem;">
    <p>🥗 <strong>NutriScan</strong> - Analyse nutritionnelle intelligente</p>
    <p style="font-size:0.8rem;">
        Données: <a href="https://world.openfoodfacts.org" target="_blank">OpenFoodFacts</a> | 
        IA: Ollama (Mistral & Phi-3)
    </p>
</div>
""", unsafe_allow_html=True)
