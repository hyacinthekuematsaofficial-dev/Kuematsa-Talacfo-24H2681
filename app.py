import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import hashlib
                  geographie REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS orientations
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  moyenne_scientifique REAL,
                  moyenne_litteraire REAL,
                  orientation TEXT,
                  date_orientation TIMESTAMP)''')
    conn.commit()
    conn.close()

def hash_password(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

# ==================== MÉTIERS ====================

METIERS_SCIENTIFIQUE = {
    "Medecin": {
        "description": "Diagnostique et traite les maladies. Etudes: 9-12 ans.",
        "salaire": "3000-8000 €/mois",
        "image": "https://cdn.pixabay.com/photo/2020/10/15/14/32/doctor-5657994_640.jpg"
    },
    "Ingenieur Informatique": {
        "description": "Concoit des logiciels et des systemes informatiques.",
        "salaire": "2800-6000 €/mois",
        "image": "https://cdn.pixabay.com/photo/2016/11/19/14/00/code-1839406_640.jpg"
    },
    "Architecte": {
        "description": "Concoit des batiments et supervise les travaux.",
        "salaire": "2500-7000 €/mois",
        "image": "https://cdn.pixabay.com/photo/2016/11/18/17/46/architect-1836070_640.jpg"
    },
    "Chercheur": {
        "description": "Mene des experiences pour faire avancer la science.",
        "salaire": "2200-5000 €/mois",
        "image": "https://cdn.pixabay.com/photo/2016/02/19/11/19/laboratory-1210472_640.jpg"
    }
}

METIERS_LITTERAIRE = {
    "Avocat": {
        "description": "Defend les clients devant la justice.",
        "salaire": "3000-10000 €/mois",
        "image": "https://cdn.pixabay.com/photo/2017/09/01/20/23/lawyer-2704888_640.jpg"
    },
    "Journaliste": {
        "description": "Recherche et redige des articles.",
        "salaire": "1800-4500 €/mois",
        "image": "https://cdn.pixabay.com/photo/2015/11/19/21/10/glasses-1052010_640.jpg"
    },
    "Enseignant": {
        "description": "Transmet des connaissances aux eleves.",
        "salaire": "2000-3500 €/mois",
        "image": "https://cdn.pixabay.com/photo/2015/01/20/13/13/teacher-605689_640.jpg"
    },
    "Psychologue": {
        "description": "Aide les personnes en difficulte psychologique.",
        "salaire": "2200-5000 €/mois",
        "image": "https://cdn.pixabay.com/photo/2016/11/22/19/08/human-1850195_640.jpg"
    }
}

def calculer_orientation(notes):
    moy_sci = (notes['mathematiques']*3 + notes['physique_chimie']*3 + notes['svt']*2) / 8
    moy_lit = (notes['anglais']*2 + notes['francais']*2 + notes['histoire']*2 + 
               notes['education_civique']*2 + notes['geographie']*2) / 10
    orientation = "Scientifique" if moy_sci >= moy_lit else "Litteraire"
    return moy_sci, moy_lit, orientation

def lance_confettis():
    st.balloons()
    time.sleep(0.3)
    st.snow()

# ==================== INITIALISATION ====================

init_db()

# Session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.user_nom = None
    st.session_state.user_role = None

if 'theme' not in st.session_state:
    st.session_state.theme = "light"

# ==================== CSS POUR LE THEME ====================

if st.session_state.theme == "dark":
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #f5f5f5 0%, #ffffff 100%);
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# ==================== SIDEBAR ====================

st.sidebar.title("Menu Principal")

# Bouton theme
if st.sidebar.button("Changer theme"):
    st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
    st.rerun()

# Menu selon connexion
if not st.session_state.logged_in:
    choix = st.sidebar.radio("Navigation", ["Accueil", "Connexion", "Inscription"])
else:
    if st.session_state.user_role == "eleve":
        choix = st.sidebar.radio("Navigation", ["Tableau de bord", "Formulaire", "Resultat", "Deconnexion"])
    elif st.session_state.user_role == "admin":
        choix = st.sidebar.radio("Navigation", ["Tableau de bord", "Gestion", "Deconnexion"])
    else:
        choix = st.sidebar.radio("Navigation", ["Tableau de bord", "Consulter", "Deconnexion"])
    
    st.sidebar.write(f"Connecte: {st.session_state.user_nom} ({st.session_state.user_role})")

# ==================== ACCUEIL ====================

if choix == "Accueil":
    st.title("Orientation Scolaire")
    st.markdown("""
    ### Aidez les eleves de 3eme a choisir leur voie !
    
    - **Serie Scientifique**: Maths, Physique, SVT
    - **Serie Litteraire**: Francais, Anglais, Histoire
    
    **Comment ca marche ?**
    1. Creez un compte
    2. Entrez vos notes
    3. Decouvrez votre orientation
    """)

# ==================== INSCRIPTION ====================

elif choix == "Inscription":
    st.title("Inscription")
    with st.form("register"):
        col1, col2 = st.columns(2)
        with col1:
            nom = st.text_input("Nom")
            matricule = st.text_input("Matricule")
            age = st.number_input("Age", 10, 100, 15)
        with col2:
            role = st.selectbox("Role", ["eleve", "conseiller", "admin"])
            pwd = st.text_input("Mot de passe", type="password")
            pwd2 = st.text_input("Confirmer", type="password")
        
        if st.form_submit_button("S'inscrire"):
            if pwd != pwd2:
                st.error("Les mots de passe ne correspondent pas")
            else:
                conn = sqlite3.connect('orientation.db')
                c = conn.cursor()
                try:
                    c.execute("INSERT INTO users (nom, matricule, age, role, password) VALUES (?,?,?,?,?)",
                             (nom, matricule, age, role, hash_password(pwd)))
                    conn.commit()
                    st.success("Inscription reussie !")
                    st.balloons()
                except:
                    st.error("Ce matricule existe deja")
                conn.close()

# ==================== CONNEXION ====================

elif choix == "Connexion":
    st.title("Connexion")
    with st.form("login"):
        matricule = st.text_input("Matricule")
        pwd = st.text_input("Mot de passe", type="password")
        if st.form_submit_button("Se connecter"):
            conn = sqlite3.connect('orientation.db')
            c = conn.cursor()
            c.execute("SELECT id, nom, role FROM users WHERE matricule=? AND password=?", 
                     (matricule, hash_password(pwd)))
            user = c.fetchone()
            conn.close()
            if user:
                st.session_state.logged_in = True
                st.session_state.user_id = user[0]
                st.session_state.user_nom = user[1]
                st.session_state.user_role = user[2]
                st.success(f"Bienvenue {user[1]} !")
                st.rerun()
            else:
                st.error("Matricule ou mot de passe incorrect")

# ==================== TABLEAU DE BORD ====================

elif choix == "Tableau de bord":
    st.title(f"Tableau de bord - {st.session_state.user_nom}")
    
    conn = sqlite3.connect('orientation.db')
    c = conn.cursor()
    c.execute("SELECT orientation, date_orientation FROM orientations WHERE user_id=? ORDER BY date_orientation DESC LIMIT 1",
             (st.session_state.user_id,))
    result = c.fetchone()
    conn.close()
    
    if st.session_state.user_role == "eleve":
        if result:
            st.success(f"Votre orientation: {result[0]}")
        else:
            st.info("Remplissez le formulaire de notes pour obtenir votre orientation")

# ==================== FORMULAIRE ====================

elif choix == "Formulaire":
    st.title("Vos notes")
    
    with st.form("notes_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Matieres scientifiques")
            maths = st.number_input("Mathematiques (x3)", 0.0, 20.0, 10.0)
            physique = st.number_input("Physique-Chimie (x3)", 0.0, 20.0, 10.0)
            svt = st.number_input("SVT (x2)", 0.0, 20.0, 10.0)
        
        with col2:
            st.subheader("Matieres litteraires")
            anglais = st.number_input("Anglais (x2)", 0.0, 20.0, 10.0)
            francais = st.number_input("Francais (x2)", 0.0, 20.0, 10.0)
            histoire = st.number_input("Histoire (x2)", 0.0, 20.0, 10.0)
            education = st.number_input("Education civique (x2)", 0.0, 20.0, 10.0)
            geo = st.number_input("Geographie (x2)", 0.0, 20.0, 10.0)
        
        submitted = st.form_submit_button("Calculer mon orientation")
        
        if submitted:
            notes = {
                'mathematiques': maths, 'physique_chimie': physique, 'svt': svt,
                'anglais': anglais, 'francais': francais, 'histoire': histoire,
                'education_civique': education, 'geographie': geo
            }
            
            moy_sci, moy_lit, orientation = calculer_orientation(notes)
            
            conn = sqlite3.connect('orientation.db')
            c = conn.cursor()
            c.execute("""INSERT INTO notes (user_id, mathematiques, anglais, francais, 
                         physique_chimie, svt, histoire, education_civique, geographie)
                         VALUES (?,?,?,?,?,?,?,?,?)""",
                     (st.session_state.user_id, maths, anglais, francais, physique, 
                      svt, histoire, education, geo))
            c.execute("""INSERT INTO orientations (user_id, moyenne_scientifique, 
                         moyenne_litteraire, orientation, date_orientation)
                         VALUES (?,?,?,?,?)""",
                     (st.session_state.user_id, moy_sci, moy_lit, orientation, datetime.now()))
            conn.commit()
            conn.close()
            
            st.success(f"Vous etes en serie {orientation} !")
            lance_confettis()
            
            col1, col2 = st.columns(2)
            col1.metric("Moyenne Scientifique", f"{moy_sci:.2f}/20")
            col2.metric("Moyenne Litteraire", f"{moy_lit:.2f}/20")
            
            time.sleep(2)
            st.rerun()

# ==================== RESULTAT ====================

elif choix == "Resultat":
    st.title("Votre resultat")
    
    conn = sqlite3.connect('orientation.db')
    c = conn.cursor()
    c.execute("""SELECT moyenne_scientifique, moyenne_litteraire, orientation, date_orientation 
                 FROM orientations WHERE user_id=? ORDER BY date_orientation DESC LIMIT 1""",
             (st.session_state.user_id,))
    result = c.fetchone()
    conn.close()
    
    if result:
        moy_sci, moy_lit, orientation, date_ori = result
        
        if orientation == "Scientifique":
            st.markdown("""
            <div style='background: linear-gradient(135deg, #667eea, #764ba2); 
                        padding: 30px; border-radius: 20px; text-align: center'>
                <h1 style='color:white'>Serie Scientifique</h1>
                <p style='color:white'>Felicitations !</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='background: linear-gradient(135deg, #f093fb, #f5576c); 
                        padding: 30px; border-radius: 20px; text-align: center'>
                <h1 style='color:white'>Serie Litteraire</h1>
                <p style='color:white'>Felicitations !</p>
            </div>
            """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        col1.metric("Moyenne Scientifique", f"{moy_sci:.2f}/20")
        col2.metric("Moyenne Litteraire", f"{moy_lit:.2f}/20")
        
        st.subheader("Metiers possibles")
        
        if orientation == "Scientifique":
            for metier, infos in METIERS_SCIENTIFIQUE.items():
                with st.expander(f"{metier}"):
                    st.write(f"Description: {infos['description']}")
                    st.write(f"Salaire: {infos['salaire']}")
        else:
            for metier, infos in METIERS_LITTERAIRE.items():
                with st.expander(f"{metier}"):
                    st.write(f"Description: {infos['description']}")
                    st.write(f"Salaire: {infos['salaire']}")
    else:
        st.warning("Remplissez d'abord le formulaire de notes")

# ==================== GESTION (ADMIN) ====================

elif choix == "Gestion" and st.session_state.user_role == "admin":
    st.title("Gestion des utilisateurs")
    
    conn = sqlite3.connect('orientation.db')
    df = pd.read_sql_query("SELECT id, nom, matricule, age, role FROM users", conn)
    st.dataframe(df)
    conn.close()

# ==================== CONSULTER (CONSEILLER) ====================

elif choix == "Consulter" and st.session_state.user_role == "conseiller":
    st.title("Liste des eleves")
    
    conn = sqlite3.connect('orientation.db')
    query = """
        SELECT u.nom, u.matricule, u.age, o.orientation 
        FROM users u
        LEFT JOIN orientations o ON u.id = o.user_id
        WHERE u.role = 'eleve'
    """
    df = pd.read_sql_query(query, conn)
    st.dataframe(df)
    conn.close()

# ==================== DECONNEXION ====================

elif choix == "Deconnexion":
    for key in ['logged_in', 'user_id', 'user_nom', 'user_role']:
        if key in st.session_state:
            del st.session_state[key]
    st.success("Deconnecte")
    st.rerun()

st.markdown("---")
st.caption("Plateforme d'Orientation Scolaire")
