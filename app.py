import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import hashlib

# Configuration de la page
st.set_page_config(page_title="Orientation Scolaire", page_icon="🎓")

# ==================== BASE DE DONNEES ====================

def init_db():
    conn = sqlite3.connect('orientation.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, nom TEXT, matricule TEXT, age INTEGER, role TEXT, password TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, user_id INTEGER, maths REAL, anglais REAL, francais REAL, physique REAL, svt REAL, histoire REAL, education REAL, geo REAL)')
    c.execute('CREATE TABLE IF NOT EXISTS orientations (id INTEGER PRIMARY KEY, user_id INTEGER, moyenne_science REAL, moyenne_lettres REAL, orientation TEXT, date TEXT)')
    conn.commit()
    conn.close()

def hash_password(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

def calculer_orientation(maths, physique, svt, anglais, francais, histoire, education, geo):
    moyenne_science = (maths*3 + physique*3 + svt*2) / 8
    moyenne_lettres = (anglais*2 + francais*2 + histoire*2 + education*2 + geo*2) / 10
    if moyenne_science >= moyenne_lettres:
        return moyenne_science, moyenne_lettres, "Scientifique"
    else:
        return moyenne_science, moyenne_lettres, "Litteraire"

init_db()

# ==================== SESSION ====================

if 'connecte' not in st.session_state:
    st.session_state.connecte = False
    st.session_state.user_id = None
    st.session_state.user_nom = None
    st.session_state.user_role = None

# ==================== SIDEBAR ====================

st.sidebar.title("Menu")

if not st.session_state.connecte:
    menu = st.sidebar.radio("", ["Accueil", "Connexion", "Inscription"])
else:
    st.sidebar.write(f"Bonjour {st.session_state.user_nom}")
    st.sidebar.write(f"Role: {st.session_state.user_role}")
    if st.session_state.user_role == "eleve":
        menu = st.sidebar.radio("", ["Accueil", "Mes notes", "Mon resultat", "Deconnexion"])
    else:
        menu = st.sidebar.radio("", ["Accueil", "Voir les eleves", "Deconnexion"])

# ==================== PAGE ACCUEIL ====================

if menu == "Accueil":
    st.title("Orientation Scolaire")
    st.write("""
    ### Bienvenue !
    
    Cette application aide les eleves de 3eme a choisir entre :
    - **Serie Scientifique** (Maths, Physique, SVT)
    - **Serie Litteraire** (Francais, Anglais, Histoire)
    
    **Comment ca marche ?**
    1. Creez un compte
    2. Entrez vos notes
    3. Obtenez votre orientation
    """)

# ==================== INSCRIPTION ====================

elif menu == "Inscription":
    st.title("Creer un compte")
    
    with st.form("form_inscription"):
        nom = st.text_input("Nom complet")
        matricule = st.text_input("Matricule")
        age = st.number_input("Age", 10, 100, 15)
        role = st.selectbox("Role", ["eleve", "conseiller", "admin"])
        password = st.text_input("Mot de passe", type="password")
        password2 = st.text_input("Confirmer", type="password")
        
        if st.form_submit_button("S'inscrire"):
            if not nom or not matricule or not password:
                st.error("Tous les champs sont obligatoires")
            elif password != password2:
                st.error("Les mots de passe ne correspondent pas")
            else:
                conn = sqlite3.connect('orientation.db')
                c = conn.cursor()
                try:
                    c.execute("INSERT INTO users (nom, matricule, age, role, password) VALUES (?,?,?,?,?)",
                             (nom, matricule, age, role, hash_password(password)))
                    conn.commit()
                    st.success("Inscription reussie ! Connectez-vous.")
                    st.balloons()
                except:
                    st.error("Ce matricule existe deja")
                conn.close()

# ==================== CONNEXION ====================

elif menu == "Connexion":
    st.title("Connexion")
    
    with st.form("form_connexion"):
        matricule = st.text_input("Matricule")
        password = st.text_input("Mot de passe", type="password")
        
        if st.form_submit_button("Se connecter"):
            conn = sqlite3.connect('orientation.db')
            c = conn.cursor()
            c.execute("SELECT id, nom, role FROM users WHERE matricule=? AND password=?", 
                     (matricule, hash_password(password)))
            user = c.fetchone()
            conn.close()
            
            if user:
                st.session_state.connecte = True
                st.session_state.user_id = user[0]
                st.session_state.user_nom = user[1]
                st.session_state.user_role = user[2]
                st.success(f"Bienvenue {user[1]} !")
                st.rerun()
            else:
                st.error("Matricule ou mot de passe incorrect")

# ==================== MES NOTES ====================

elif menu == "Mes notes":
    st.title("Entrez vos notes")
    st.write("Notes sur 20")
    
    with st.form("form_notes"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Scientifique")
            maths = st.number_input("Mathematiques (x3)", 0.0, 20.0, 10.0)
            physique = st.number_input("Physique-Chimie (x3)", 0.0, 20.0, 10.0)
            svt = st.number_input("SVT (x2)", 0.0, 20.0, 10.0)
        
        with col2:
            st.subheader("Litteraire")
            anglais = st.number_input("Anglais (x2)", 0.0, 20.0, 10.0)
            francais = st.number_input("Francais (x2)", 0.0, 20.0, 10.0)
            histoire = st.number_input("Histoire (x2)", 0.0, 20.0, 10.0)
            education = st.number_input("Education civique (x2)", 0.0, 20.0, 10.0)
            geo = st.number_input("Geographie (x2)", 0.0, 20.0, 10.0)
        
        if st.form_submit_button("Calculer mon orientation"):
            # Calcul
            moy_sci, moy_let, orientation = calculer_orientation(maths, physique, svt, anglais, francais, histoire, education, geo)
            
            # Sauvegarde dans la base
            conn = sqlite3.connect('orientation.db')
            c = conn.cursor()
            c.execute("INSERT INTO notes (user_id, maths, anglais, francais, physique, svt, histoire, education, geo) VALUES (?,?,?,?,?,?,?,?,?)",
                     (st.session_state.user_id, maths, anglais, francais, physique, svt, histoire, education, geo))
            c.execute("INSERT INTO orientations (user_id, moyenne_science, moyenne_lettres, orientation, date) VALUES (?,?,?,?,?)",
                     (st.session_state.user_id, moy_sci, moy_let, orientation, str(datetime.now())))
            conn.commit()
            conn.close()
            
            # Afficher le resultat
            st.success(f"Vous etes oriente en serie {orientation} !")
            st.balloons()
            
            col1, col2 = st.columns(2)
            col1.metric("Moyenne Scientifique", f"{moy_sci:.2f}/20")
            col2.metric("Moyenne Litteraire", f"{moy_let:.2f}/20")
            
            st.info("Allez dans 'Mon resultat' pour voir les details")

# ==================== MON RESULTAT ====================

elif menu == "Mon resultat":
    st.title("Mon orientation")
    
    conn = sqlite3.connect('orientation.db')
    c = conn.cursor()
    c.execute("SELECT moyenne_science, moyenne_lettres, orientation, date FROM orientations WHERE user_id=? ORDER BY id DESC LIMIT 1", (st.session_state.user_id,))
    resultat = c.fetchone()
    conn.close()
    
    if resultat:
        moy_sci, moy_let, orientation, date = resultat
        
        if orientation == "Scientifique":
            st.markdown("### 🔬 Serie Scientifique")
        else:
            st.markdown("### 📚 Serie Litteraire")
        
        col1, col2 = st.columns(2)
        col1.metric("Moyenne Scientifique", f"{moy_sci:.2f}/20")
        col2.metric("Moyenne Litteraire", f"{moy_let:.2f}/20")
        
        st.write(f"Date: {date[:19]}")
        
        # Metiers
        st.subheader("Metiers possibles")
        if orientation == "Scientifique":
            st.write("- Medecin")
            st.write("- Ingénieur")
            st.write("- Architecte")
            st.write("- Pharmacien")
            st.write("- Veterinaire")
        else:
            st.write("- Avocat")
            st.write("- Journaliste")
            st.write("- Enseignant")
            st.write("- Psychologue")
            st.write("- Ecrivain")
    else:
        st.warning("Vous n'avez pas encore rempli le formulaire de notes")

# ==================== VOIR LES ELEVES (ADMIN/CONSEILLER) ====================

elif menu == "Voir les eleves":
    st.title("Liste des eleves")
    
    conn = sqlite3.connect('orientation.db')
    df = pd.read_sql_query("SELECT nom, matricule, age FROM users WHERE role='eleve'", conn)
    conn.close()
    
    if len(df) > 0:
        st.dataframe(df)
    else:
        st.info("Aucun eleve inscrit")

# ==================== DECONNEXION ====================

elif menu == "Deconnexion":
    st.session_state.connecte = False
    st.session_state.user_id = None
    st.session_state.user_nom = None
    st.session_state.user_role = None
    st.success("Deconnecte")
    st.rerun()

st.markdown("---")
st.caption("Orientation Scolaire - Aide a choisir sa voie")
