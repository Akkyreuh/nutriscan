"""
Styles CSS personnalisés pour l'application NutriScan.

Contient les styles globaux et les composants CSS réutilisables.
"""


def get_custom_css() -> str:
    """
    Retourne le CSS personnalisé pour l'application.

    Returns:
        CSS sous forme de chaîne.
    """
    return """
    <style>
    /* ==========================================
       Variables CSS
       ========================================== */
    :root {
        --primary-color: #27ae60;
        --secondary-color: #3498db;
        --accent-color: #e74c3c;
        --background-color: #f8f9fa;
        --card-background: #ffffff;
        --text-primary: #2c3e50;
        --text-secondary: #7f8c8d;
        --border-radius: 12px;
        --shadow: 0 4px 12px rgba(0,0,0,0.08);
    }

    /* ==========================================
       Global Styles
       ========================================== */
    .stApp {
        background-color: var(--background-color);
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ==========================================
       Typography
       ========================================== */
    h1, h2, h3, h4, h5, h6 {
        color: var(--text-primary);
        font-weight: 600;
    }

    .big-title {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #27ae60, #3498db);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 0.5rem;
    }

    .subtitle {
        font-size: 1.2rem;
        color: var(--text-secondary);
        text-align: center;
        margin-bottom: 2rem;
    }

    /* ==========================================
       Cards
       ========================================== */
    .card {
        background: var(--card-background);
        border-radius: var(--border-radius);
        box-shadow: var(--shadow);
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: transform 0.2s, box-shadow 0.2s;
    }

    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    }

    .feature-card {
        background: var(--card-background);
        border-radius: var(--border-radius);
        padding: 2rem;
        text-align: center;
        box-shadow: var(--shadow);
        height: 100%;
        transition: transform 0.3s, box-shadow 0.3s;
    }

    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 32px rgba(0,0,0,0.15);
    }

    .feature-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }

    .feature-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: var(--primary-color);
        margin-bottom: 0.5rem;
    }

    .feature-description {
        color: var(--text-secondary);
        font-size: 0.95rem;
        line-height: 1.5;
    }

    /* ==========================================
       Buttons
       ========================================== */
    .stButton > button {
        background: linear-gradient(135deg, #27ae60, #2ecc71);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s;
        box-shadow: 0 4px 12px rgba(39, 174, 96, 0.3);
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(39, 174, 96, 0.4);
    }

    .stButton > button:active {
        transform: translateY(0);
    }

    /* Secondary button */
    .secondary-btn > button {
        background: white;
        color: var(--primary-color);
        border: 2px solid var(--primary-color);
    }

    /* ==========================================
       Inputs
       ========================================== */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e0e0e0;
        padding: 0.75rem 1rem;
        font-size: 1rem;
        transition: border-color 0.3s;
    }

    .stTextInput > div > div > input:focus {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 3px rgba(39, 174, 96, 0.1);
    }

    .stSelectbox > div > div {
        border-radius: 8px;
    }

    /* ==========================================
       Metrics
       ========================================== */
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: var(--shadow);
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--primary-color);
    }

    .metric-label {
        font-size: 0.9rem;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* ==========================================
       Nutri-Score Badges
       ========================================== */
    .nutriscore-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 50px;
        height: 50px;
        border-radius: 10px;
        font-size: 1.5rem;
        font-weight: 700;
        color: white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }

    .nutriscore-a { background-color: #038141; }
    .nutriscore-b { background-color: #85BB2F; }
    .nutriscore-c { background-color: #FECB02; color: #333; }
    .nutriscore-d { background-color: #EE8100; }
    .nutriscore-e { background-color: #E63E11; }

    /* ==========================================
       NOVA Badges
       ========================================== */
    .nova-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 45px;
        height: 45px;
        border-radius: 50%;
        font-size: 1.25rem;
        font-weight: 700;
        color: white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }

    .nova-1 { background-color: #038141; }
    .nova-2 { background-color: #85BB2F; }
    .nova-3 { background-color: #EE8100; }
    .nova-4 { background-color: #E63E11; }

    /* ==========================================
       Chat Interface
       ========================================== */
    .chat-container {
        max-height: 500px;
        overflow-y: auto;
        padding: 1rem;
        background: #f5f5f5;
        border-radius: 12px;
    }

    .chat-message {
        margin-bottom: 1rem;
        padding: 1rem;
        border-radius: 12px;
        max-width: 80%;
    }

    .chat-message.user {
        background: var(--primary-color);
        color: white;
        margin-left: auto;
        border-bottom-right-radius: 4px;
    }

    .chat-message.assistant {
        background: white;
        color: var(--text-primary);
        margin-right: auto;
        border-bottom-left-radius: 4px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }

    /* ==========================================
       Tables
       ========================================== */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
    }

    .dataframe th {
        background: var(--primary-color);
        color: white;
        padding: 12px;
        font-weight: 600;
    }

    .dataframe td {
        padding: 10px 12px;
        border-bottom: 1px solid #eee;
    }

    .dataframe tr:hover {
        background: #f8f9fa;
    }

    /* ==========================================
       Alerts & Info Boxes
       ========================================== */
    .info-box {
        background: linear-gradient(135deg, #e3f2fd, #bbdefb);
        border-left: 4px solid #2196f3;
        padding: 1rem 1.5rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }

    .success-box {
        background: linear-gradient(135deg, #e8f5e9, #c8e6c9);
        border-left: 4px solid #4caf50;
        padding: 1rem 1.5rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }

    .warning-box {
        background: linear-gradient(135deg, #fff3e0, #ffe0b2);
        border-left: 4px solid #ff9800;
        padding: 1rem 1.5rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }

    .error-box {
        background: linear-gradient(135deg, #ffebee, #ffcdd2);
        border-left: 4px solid #f44336;
        padding: 1rem 1.5rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }

    /* ==========================================
       Hero Section
       ========================================== */
    .hero-section {
        text-align: center;
        padding: 3rem 2rem;
        background: linear-gradient(135deg, #e8f5e9, #e3f2fd);
        border-radius: 20px;
        margin-bottom: 2rem;
    }

    .hero-emoji {
        font-size: 5rem;
        margin-bottom: 1rem;
    }

    /* ==========================================
       Footer
       ========================================== */
    .custom-footer {
        text-align: center;
        padding: 2rem;
        color: var(--text-secondary);
        font-size: 0.9rem;
        border-top: 1px solid #eee;
        margin-top: 3rem;
    }

    /* ==========================================
       Animations
       ========================================== */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .fade-in {
        animation: fadeIn 0.5s ease-out;
    }

    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }

    .pulse {
        animation: pulse 2s infinite;
    }

    /* ==========================================
       Responsive
       ========================================== */
    @media (max-width: 768px) {
        .big-title {
            font-size: 2rem;
        }

        .feature-card {
            padding: 1.5rem;
        }

        .hero-section {
            padding: 2rem 1rem;
        }
    }
    </style>
    """


def get_sidebar_css() -> str:
    """
    Retourne le CSS pour la sidebar.

    Returns:
        CSS de la sidebar.
    """
    return """
    <style>
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }

    [data-testid="stSidebar"] .stMarkdown {
        color: white;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: white;
    }

    [data-testid="stSidebar"] .stSelectbox label {
        color: white;
    }
    </style>
    """


def inject_custom_css():
    """
    Injecte le CSS personnalisé dans l'application Streamlit.

    À appeler au début de chaque page.
    """
    import streamlit as st
    st.markdown(get_custom_css(), unsafe_allow_html=True)


def render_topbar(current_page: str = ""):
    """
    Affiche une barre de navigation en haut de la page avec des liens HTML.

    Args:
        current_page: Nom de la page actuelle pour la mettre en surbrillance.
    """
    import streamlit as st

    st.markdown("""
    <style>
    .nav-container {
        display: flex;
        justify-content: center;
        gap: 10px;
        padding: 15px;
        background: linear-gradient(135deg, #27ae60, #2ecc71);
        border-radius: 12px;
        margin-bottom: 25px;
        flex-wrap: wrap;
    }
    .nav-link {
        color: white !important;
        text-decoration: none !important;
        padding: 10px 20px;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.95rem;
        transition: all 0.3s;
        background: rgba(255,255,255,0.1);
    }
    .nav-link:hover {
        background: rgba(255,255,255,0.25);
        transform: translateY(-2px);
    }
    </style>
    
    <div class="nav-container">
        <a href="/1_Accueil" class="nav-link">🏠 Accueil</a>
        <a href="/2_Recherche" class="nav-link">🔍 Recherche</a>
        <a href="/3_Comparateur" class="nav-link">⚖️ Comparateur</a>
        <a href="/4_Chatbot" class="nav-link">💬 Chatbot</a>
        <a href="/5_Statistiques" class="nav-link">📊 Statistiques</a>
    </div>
    """, unsafe_allow_html=True)


def create_hero_section(
    emoji: str,
    title: str,
    subtitle: str
) -> str:
    """
    Crée une section hero HTML.

    Args:
        emoji: Emoji principal.
        title: Titre.
        subtitle: Sous-titre.

    Returns:
        HTML de la section hero.
    """
    return f"""
    <div class="hero-section fade-in">
        <div class="hero-emoji">{emoji}</div>
        <h1 class="big-title">{title}</h1>
        <p class="subtitle">{subtitle}</p>
    </div>
    """
