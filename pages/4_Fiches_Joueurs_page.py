import streamlit as st
import pandas as pd
import os
import plotly.express as px
import base64

# Logo
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        return base64.b64encode(f.read()).decode()

img_base64 = get_base64_of_bin_file("images/logo.png")
html_code = f"""
<style>
.logo-top-right {{ position: fixed; top: 10px; right: 10px; z-index: 9999; max-width: 150px; }}
.logo-top-right img {{ width: 100%; height: auto; display: block; }}
</style>
<div class="logo-top-right"><img src="data:image/png;base64,{img_base64}" /></div>
"""
st.markdown(html_code, unsafe_allow_html=True)

st.title("Fiches Joueurs")

saison = st.session_state.get("saison", "2026-2027")

# Chargement des données
df_fiche_joueur = pd.read_excel(
    f"data/{saison}/Informations joueurs.xlsx"
)
df_fiche_joueur.columns = df_fiche_joueur.columns.str.strip()
if 'Date de naissance' in df_fiche_joueur.columns:
    df_fiche_joueur['Date de naissance'] = pd.to_datetime(df_fiche_joueur['Date de naissance'], errors='coerce')

joueurs = sorted(df_fiche_joueur['Nom du joueur'].dropna().unique().tolist())
joueur_choisi = st.selectbox("Sélectionner un joueur", joueurs)
df_joueur = df_fiche_joueur[df_fiche_joueur['Nom du joueur'] == joueur_choisi]

col1, col2 = st.columns([1, 2])
with col1:
    chemin_photos = "Photos joueurs"
    image_trouvee = False
    for ext in ['.jpg', '.jpeg', '.png']:
        chemin_img = os.path.join(chemin_photos, joueur_choisi + ext)
        if os.path.isfile(chemin_img):
            st.image(chemin_img, caption=joueur_choisi, width=200)
            image_trouvee = True
            break
    if not image_trouvee:
        st.warning("📸 Aucune image trouvée.")
with col2:
    st.subheader(f"Informations sur {joueur_choisi}")
    for col in ['Poste', 'Date de naissance', 'Taille', 'Poids', 'Nationalité']:
        if col in df_joueur.columns:
            val = df_joueur[col].values[0]
            if col == 'Date de naissance' and pd.notnull(val):
                val = pd.to_datetime(val).strftime('%d/%m/%Y')
            st.write(f"**{col} :** {val}")

# Temps de jeu
df_stats = pd.read_excel(
    f"data/{saison}/Temps de jeu.xlsx"
)
df_stats.columns = df_stats.columns.str.strip()
df_stats_f = df_stats[df_stats['Nom du joueur'] == joueur_choisi]

st.subheader("Temps de jeu")
if not df_stats_f.empty:
    cols = [
        'Temps de jeu Total (min)',
        'Temps de jeu N1 (min)',
        'Temps de jeu CDF (min)',
        'Temps de jeu Matchs Amicaux (min)',
        'Temps de jeu Réserve (min)'
    ]
    df_leg = df_stats_f[cols].copy()
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"]*len(cols)) + " |"
    rows = ["| " + " | ".join(str(int(x)) if isinstance(x,(int,float)) and x==int(x) else str(x) for x in r) + " |" for r in df_leg.values]
    st.markdown("\n".join([header, sep] + rows))
    tot = df_leg.sum()
    labels = ['N1','CDF','Matchs Amicaux','Réserve']
    values = [tot[c] for c in cols[1:]]
    fig = px.pie(names=labels, values=values, color_discrete_sequence=px.colors.qualitative.Pastel)
    fig.update_traces(textinfo='percent+label')
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("ℹ️ Aucune statistique disponible pour ce joueur.")

# Détail des matchs
st.subheader("Détails matchs")
if not df_stats_f.empty:
    cols = [
        'Nombre de matchs Total',
        'Nombre de Titularisation Totale',
        'Entrée en jeu Total',
        'Nombre matchs N1',
        'Nombre de Titularisation N1',
        'Entrée en jeu N1',
        'Nombre matchs CDF',
        'Nombre de Titularisation CDF',
        'Entrée en jeu CDF',
        'Nombre matchs Réserve',
        'Nombre matchs amicaux'
    ]
    df_leg = df_stats_f[cols].copy()

    # --- Tableau Markdown ---
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"]*len(cols)) + " |"
    rows = [
        "| " + " | ".join(
            str(int(x)) if isinstance(x,(int,float)) and x==int(x) else str(x) 
            for x in r
        ) + " |" for r in df_leg.values
    ]
    st.markdown("\n".join([header, sep] + rows))

# --- Camemberts côte à côte ---
st.subheader("Répartition des matchs")

col1, col2 = st.columns(2)

# ----- Total -----
with col1:
    st.markdown("### Total")
    if not df_stats_f.empty:
        labels_total = ['N1','CDF','Matchs Amicaux','Réserve']
        values_total = [
            int(df_leg['Nombre matchs N1'].sum()),
            int(df_leg['Nombre matchs CDF'].sum()),
            int(df_leg['Nombre matchs amicaux'].sum()),
            int(df_leg['Nombre matchs Réserve'].sum())
        ]
        fig_total = px.pie(
            names=labels_total,
            values=values_total,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_total.update_traces(textinfo='percent+label')
        st.plotly_chart(fig_total, use_container_width=True)
    else:
        st.info("ℹ️ Aucune statistique disponible pour ce joueur.")

# ----- N3 -----
with col2:
    st.markdown("### N1")
    if not df_stats_f.empty:
        # Vérification robuste des colonnes
        def get_col(df, search):
            cols = [c for c in df.columns if search in c]
            return cols[0] if cols else None

        tit_col = get_col(df_leg, "Nombre de Titularisation N1")
        entree_col = get_col(df_leg, "Entrée en jeu N1")
        non_entree_col = get_col(df_leg, "Non entrée en jeu N1")
        hors_groupe_col = get_col(df_leg, "Hors groupe N1")

        tit = int(df_leg[tit_col].sum()) if tit_col else 0
        entree = int(df_leg[entree_col].sum()) if entree_col else 0
        non_entree = int(df_leg[non_entree_col].sum()) if non_entree_col else 0
        hors_groupe = int(df_leg[hors_groupe_col].sum()) if hors_groupe_col else 0

        labels_n3 = ["Titularisations", "Entrées en jeu", "Non-entrées en jeu", "Hors groupe"]
        values_n3 = [tit, entree, non_entree, hors_groupe]

        fig_n3 = px.pie(
            names=labels_n3,
            values=values_n3,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_n3.update_traces(textinfo='percent+label')
        st.plotly_chart(fig_n3, use_container_width=True)
    else:
        st.info("ℹ️ Aucune statistique disponible pour ce joueur.")





# --- Statistiques Buts et Passes D ---
import streamlit as st
import pandas as pd

st.subheader("Statistiques Buts & Passes Décisives")

if not df_stats_f.empty:
    stats_cols = {
        "Total": ["Buts Total", "Passes D Total"],
        "N1": ["Buts N1", "Passes D N1"],
        "CDF": ["Buts CDF", "Passes D CDF"],
        "Réserve": ["Buts Réserve", "Passes D Réserve"],
        "Amicaux": ["Buts Matchs Amicaux", "Passes D Matchs Amicaux"]
    }

    data = []
    for comp, cols in stats_cols.items():
        buts = int(df_stats_f[cols[0]].sum())
        passes = int(df_stats_f[cols[1]].sum())
        data.append([comp, buts, passes])

    df_buts_passes = pd.DataFrame(data, columns=["Compétition", "Buts", "Passes D"])

    # Affichage sans numéro de ligne
    st.markdown(df_buts_passes.to_html(index=False), unsafe_allow_html=True)

else:
    st.info("ℹ️ Aucune statistique disponible pour ce joueur.")












# Graphs supplémentaires par type...
# (similaire aux blocs précédents, en utilisant df_stats_f)

# Présences entraînements
df_pres = pd.read_excel(
    f"data/{saison}/Présences.xlsx"
)
df_pres.columns = df_pres.columns.str.strip()
pres_f = df_pres[df_pres['Nom du joueur'] == joueur_choisi]
st.subheader("Présences Entraînement")
if not pres_f.empty:
    cols = ['Nombre entrainements total','Présences','Absences','Blessures','Malade','Réserve','Sélections', 'Réathlé']
    df_leg = pres_f[cols].copy()
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"]*len(cols)) + " |"
    rows = ["| " + " | ".join(str(int(x)) if isinstance(x,(int,float)) and x==int(x) else str(x) for x in r)+ " |" for r in df_leg.values]
    st.markdown("\n".join([header, sep] + rows))
    tot = df_leg.sum()
    labels = cols[1:]
    values = [tot[c] for c in labels]
    fig = px.pie(names=labels, values=values, color_discrete_sequence=px.colors.qualitative.Pastel)
    fig.update_traces(textinfo='percent+label')
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("ℹ️ Aucune statistique disponible pour ce joueur.")

# Poids & Masse Grasse
df_poids = pd.read_excel(
    f"data/{saison}/Poids-Masse grasse.xlsx"
)
df_leg_p = df_poids[df_poids['Nom du joueur'] == joueur_choisi]

if not df_leg_p.empty:
    st.subheader("Poids")
    if all(c in df_leg_p.columns for c in ['Date','Poids (en kg)']):
        df_l = df_leg_p[['Date','Poids (en kg)']].copy()
        df_l['Date'] = pd.to_datetime(df_l['Date'])
        df_l = df_l.sort_values('Date')
        df_l['Date affichée'] = df_l['Date'].dt.strftime('%d/%m/%Y')
        st.markdown("\n".join([
            "| Date | Poids (en kg) |",
            "|---|---|"
        ] + [f"| {row[0]} | {row[1]} |" for row in df_l[['Date affichée','Poids (en kg)']].values]))
        fig = px.line(df_l, x='Date affichée', y='Poids (en kg)', title="", markers=True)
        fig.update_layout(xaxis_title="Date", yaxis_title="Poids (en kg)")
        st.plotly_chart(fig)
    else:
        st.warning("⚠️ Colonnes poids manquantes")
else:
    st.info("ℹ️ Aucune donnée de poids")

# Masse Grasse
if not df_leg_p.empty:
    st.subheader("Masse Grasse")
    if all(c in df_leg_p.columns for c in ['Date','MG (%)']):
        df_l = df_leg_p[['Date','MG (%)']].copy()
        df_l['Date'] = pd.to_datetime(df_l['Date'])
        df_l = df_l.sort_values('Date')
        df_l['Date affichée'] = df_l['Date'].dt.strftime('%d/%m/%Y')
        df_l['MG (%)'] = pd.to_numeric(df_l['MG (%)'], errors='coerce')
        if df_l['MG (%)'].max() <= 1:
            df_l['MG (%)'] *= 100
        df_l['MG affichée'] = df_l['MG (%)'].map(lambda x: f"{x:.1f} %" if pd.notnull(x) else "—")
        st.markdown("\n".join([
            "| Date | Masse grasse (%) |",
            "|---|---|"
        ] + [f"| {r[0]} | {r[1]} |" for r in df_l[['Date affichée','MG affichée']].values]))
        fig = px.line(df_l, x='Date affichée', y='MG (%)', title="", markers=True)
        fig.update_layout(xaxis_title="Date", yaxis_title="Masse grasse (%)")
        st.plotly_chart(fig)
    else:
        st.warning("⚠️ Colonnes masse grasse manquantes")
else:
    st.info("ℹ️ Aucune donnée de masse grasse")




# ============================================================
# ANALYSE GPS CATAPULT
# ============================================================

st.markdown("---")
st.header("Analyse GPS")

# ------------------------------------------------------------
# 1. CHARGEMENT DES DONNÉES
# ------------------------------------------------------------

chemin_gps = "data/DonneesGPSPropres.xlsx"
chemin_infos = f"data/{saison}/Informations joueurs.xlsx"

try:
    df_gps = pd.read_excel(chemin_gps)
    df_infos_gps = pd.read_excel(chemin_infos)

except FileNotFoundError as e:
    st.error(f"Fichier introuvable : {e.filename}")
    st.stop()

# Nettoyage des noms de colonnes
df_gps.columns = (
    df_gps.columns.astype(str)
    .str.replace("\ufeff", "", regex=False)
    .str.replace("\xa0", " ", regex=False)
    .str.strip()
)

df_infos_gps.columns = (
    df_infos_gps.columns.astype(str)
    .str.replace("\ufeff", "", regex=False)
    .str.replace("\xa0", " ", regex=False)
    .str.strip()
)

# Vérification des colonnes indispensables
colonnes_obligatoires = [
    "Type",
    "Date",
    "MD",
    "Player Name",
    "Duration (min)"
]

colonnes_manquantes = [
    col for col in colonnes_obligatoires
    if col not in df_gps.columns
]

if colonnes_manquantes:
    st.error(
        f"Colonnes manquantes dans le fichier GPS : "
        f"{colonnes_manquantes}"
    )
    st.write("Colonnes disponibles :", df_gps.columns.tolist())
    st.stop()

if "Nom du joueur" not in df_infos_gps.columns or "Poste" not in df_infos_gps.columns:
    st.error(
        "Le fichier Informations joueurs.xlsx doit contenir "
        "les colonnes 'Nom du joueur' et 'Poste'."
    )
    st.stop()

# Conversion des dates et des valeurs numériques
df_gps["Date"] = pd.to_datetime(
    df_gps["Date"],
    errors="coerce"
)

colonnes_gps = [
    "Duration (min)",
    "Distance (km)",
    "Sprint Distance (m)",
    "Player Load",
    "Top Speed",
    "Distance Per Min (m/min)",
    "Max Deceleration",
    "Max Acceleration",
    "Distance Zone 4 (km)",
    "Distance Zone 5 (km)",
    "Time Zone 4 (s)",
    "Time Zone 5 (s)",
    "Distance Decel 3-4 (km)",
    "Distance Decel >4 (km)",
    "Distance Accel 3-4 (km)",
    "Distance Accel >4 (km)",
    "Accel Count 3-4",
    "Accel Count >4",
    "Decel Count 3-4",
    "Decel Count >4"
]

# On ne conserve que les indicateurs réellement présents
indicateurs = [
    col for col in colonnes_gps
    if col in df_gps.columns
]

# Conversion des indicateurs en valeurs numériques
for col in indicateurs:
    df_gps[col] = pd.to_numeric(
        df_gps[col],
        errors="coerce"
    )

# Nettoyage des noms de joueurs
df_gps["Player Name"] = (
    df_gps["Player Name"].astype(str).str.strip()
)

df_infos_gps["Nom du joueur"] = (
    df_infos_gps["Nom du joueur"].astype(str).str.strip()
)

# Ajout du poste dans les données GPS
df_postes = (
    df_infos_gps[["Nom du joueur", "Poste"]]
    .dropna(subset=["Nom du joueur"])
    .drop_duplicates(subset=["Nom du joueur"])
)

df_gps = df_gps.merge(
    df_postes,
    left_on="Player Name",
    right_on="Nom du joueur",
    how="left"
)

# Joueur sélectionné sur la fiche
joueur_gps = str(joueur_choisi).strip()

# ------------------------------------------------------------
# 2. FONCTIONS DE COMPARAISON ET DE COLORATION
# ------------------------------------------------------------

def calculer_ecart(valeur_joueur, moyenne):
    """Calcule l'écart en pourcentage par rapport à la moyenne."""

    if pd.isna(valeur_joueur) or pd.isna(moyenne) or moyenne == 0:
        return None

    return ((valeur_joueur - moyenne) / moyenne) * 100


def couleur_ecart(ecart):
    """Retourne la couleur correspondant à l'écart."""

    if ecart is None or pd.isna(ecart):
        return ""

    if ecart > 15:
        return "background-color: #16834A; color: white;"

    elif ecart > 5:
        return "background-color: #65B985; color: #1f1f1f;"

    elif ecart >= -5:
        return "background-color: #B5DDBF; color: #1f1f1f;"

    elif ecart >= -15:
        return "background-color: #F0A04B; color: #1f1f1f;"

    else:
        return "background-color: #D94B4B; color: white;"


def afficher_tableau_gps(df_comparaison, colorer=True):
    """Affiche le tableau GPS avec coloration de la valeur joueur."""

    if df_comparaison.empty:
        st.info("Aucune donnée disponible pour cette sélection.")
        return

    colonnes_affichage = [
        "Indicateur",
        "Valeur joueur",
        "Moyenne référence",
        "Écart (%)"
    ]

    tableau = df_comparaison[colonnes_affichage].copy()

    if colorer:
        def appliquer_couleur(ligne):
            styles = [""] * len(ligne)

            ecart = ligne["Écart (%)"]
            position_valeur = ligne.index.get_loc("Valeur joueur")

            styles[position_valeur] = couleur_ecart(ecart)

            return styles

        styler = (
            tableau.style
            .apply(appliquer_couleur, axis=1)
            .format(
                {
                    "Valeur joueur": "{:.2f}",
                    "Moyenne référence": "{:.2f}",
                    "Écart (%)": "{:+.1f}%"
                },
                na_rep="—"
            )
        )

    else:
        styler = tableau.style.format(
            {
                "Valeur joueur": "{:.2f}",
                "Moyenne référence": "{:.2f}",
                "Écart (%)": "{:+.1f}%"
            },
            na_rep="—"
        )

    st.dataframe(
        styler,
        use_container_width=True,
        hide_index=True
    )


def construire_comparaison(df_joueur, df_reference, indicateurs):
    """Construit le tableau joueur / moyenne de référence."""

    resultats = []

    for indicateur in indicateurs:

        valeurs_joueur = pd.to_numeric(
            df_joueur[indicateur],
            errors="coerce"
        ).dropna()

        valeurs_reference = pd.to_numeric(
            df_reference[indicateur],
            errors="coerce"
        ).dropna()

        if valeurs_joueur.empty:
            valeur = None
        else:
            valeur = valeurs_joueur.mean()

        if valeurs_reference.empty:
            moyenne = None
        else:
            moyenne = valeurs_reference.mean()

        ecart = calculer_ecart(valeur, moyenne)

        resultats.append({
            "Indicateur": indicateur,
            "Valeur joueur": valeur,
            "Moyenne référence": moyenne,
            "Écart (%)": ecart
        })

    return pd.DataFrame(resultats)


# ------------------------------------------------------------
# 3. LÉGENDE DES COULEURS
# ------------------------------------------------------------

st.markdown("#### Légende des écarts")

legende = """
<div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:15px;">

<div style="background-color:#16834A;color:white;padding:7px 12px;border-radius:5px;">
&gt; +15 %
</div>

<div style="background-color:#65B985;color:#1f1f1f;padding:7px 12px;border-radius:5px;">
+5 % à +15 %
</div>

<div style="background-color:#B5DDBF;color:#1f1f1f;padding:7px 12px;border-radius:5px;">
-5 % à +5 %
</div>

<div style="background-color:#F0A04B;color:#1f1f1f;padding:7px 12px;border-radius:5px;">
-15 % à -5 %
</div>

<div style="background-color:#D94B4B;color:white;padding:7px 12px;border-radius:5px;">
&lt; -15 %
</div>

</div>
"""

st.markdown(legende, unsafe_allow_html=True)

st.caption(
    "Les couleurs représentent l'écart à la moyenne de référence, "
    "et non une appréciation automatique de la performance."
)

# ------------------------------------------------------------
# 4. COMPARAISON DES ENTRAÎNEMENTS
# ------------------------------------------------------------

st.markdown("---")
st.subheader("Comparaison des entraînements")

df_entrainements = df_gps[
    df_gps["Type"].astype(str).str.strip().str.lower()
    == "entrainement"
].copy()

dates_entrainements = sorted(
    df_entrainements["Date"].dropna().unique(),
    reverse=True
)

if len(dates_entrainements) == 0:

    st.info("Aucune séance d'entraînement disponible.")

else:

    date_selectionnee = st.selectbox(
        "Sélectionner une séance",
        options=dates_entrainements,
        format_func=lambda date: pd.Timestamp(date).strftime("%d/%m/%Y"),
        key="gps_date_entrainement"
    )

    df_seance = df_entrainements[
        df_entrainements["Date"] == date_selectionnee
    ].copy()

    df_joueur_seance = df_seance[
        df_seance["Player Name"] == joueur_gps
    ].copy()

    if df_joueur_seance.empty:

        st.warning(
            f"Aucune donnée GPS trouvée pour {joueur_gps} "
            "sur cette séance."
        )

    else:

        comparaison_entrainement = construire_comparaison(
            df_joueur=df_joueur_seance,
            df_reference=df_seance,
            indicateurs=indicateurs
        )

        afficher_tableau_gps(
            comparaison_entrainement,
            colorer=True
        )

        st.caption(
            "Référence : moyenne de l'ensemble des joueurs "
            "ayant des données GPS sur cette séance."
        )


# ------------------------------------------------------------
# 5. COMPARAISON DES MATCHS
# ------------------------------------------------------------

st.markdown("---")
st.subheader("Comparaison des matchs")

# Un match est identifié par MD = M
df_matchs = df_gps[
    df_gps["MD"].astype(str).str.strip().str.upper() == "M"
].copy()

# On conserve les types de matchs disponibles
matchs_disponibles = sorted(
    df_matchs["Type"].dropna().astype(str).unique(),
    reverse=True
)

if len(matchs_disponibles) == 0:

    st.info(
        "Aucun match identifié avec MD = M dans le fichier GPS."
    )

else:

    match_selectionne = st.selectbox(
        "Sélectionner un match",
        options=matchs_disponibles,
        key="gps_match_selectionne"
    )

    df_match_selectionne = df_matchs[
        df_matchs["Type"].astype(str) == match_selectionne
    ].copy()

    df_joueur_match = df_match_selectionne[
        df_match_selectionne["Player Name"] == joueur_gps
    ].copy()

    if df_joueur_match.empty:

        st.warning(
            f"Aucune donnée GPS trouvée pour {joueur_gps} "
            "sur ce match."
        )

    else:

        # Durée jouée par le joueur sur le match
        duree_joueur = df_joueur_match["Duration (min)"].max()

        st.write(
            f"**Temps de jeu :** {duree_joueur:.1f} minutes"
            if pd.notna(duree_joueur)
            else "**Temps de jeu :** non renseigné"
        )

        # Recherche du poste du joueur
        poste_joueur = df_joueur_match["Poste"].dropna()

        if poste_joueur.empty:

            st.warning(
                "Le poste du joueur n'a pas été trouvé dans "
                "Informations joueurs.xlsx. Vérifie la correspondance "
                "entre les noms des joueurs."
            )

        else:

            poste_joueur = poste_joueur.iloc[0]

            st.write(f"**Poste :** {poste_joueur}")

            # Référence : joueurs du même poste ayant joué
            # strictement plus de 85 minutes sur les matchs MD = M
            df_reference_match = df_matchs[
                (df_matchs["Poste"] == poste_joueur)
                & (df_matchs["Duration (min)"] > 85)
            ].copy()

            # Le joueur doit avoir joué strictement plus de 85 min
            # pour bénéficier de la comparaison et de la coloration
            if pd.notna(duree_joueur) and duree_joueur > 85:

                comparaison_match = construire_comparaison(
                    df_joueur=df_joueur_match,
                    df_reference=df_reference_match,
                    indicateurs=indicateurs
                )

                afficher_tableau_gps(
                    comparaison_match,
                    colorer=True
                )

                st.caption(
                    "Référence : moyenne des participations de plus "
                    "de 85 minutes des joueurs évoluant au même poste, "
                    "sur l'ensemble des matchs disponibles."
                )

            else:

                st.info(
                    "Le joueur a joué 85 minutes ou moins. "
                    "Les données sont affichées sans comparaison "
                    "ni coloration."
                )

                comparaison_match = construire_comparaison(
                    df_joueur=df_joueur_match,
                    df_reference=pd.DataFrame(columns=indicateurs),
                    indicateurs=indicateurs
                )

                afficher_tableau_gps(
                    comparaison_match,
                    colorer=False
                )
