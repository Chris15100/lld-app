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
# GPS – COMPARAISON INDIVIDUELLE ENTRAINEMENTS ET MATCHS
# ============================================================

st.divider()
st.title("📊 Analyse GPS individuelle")


# ============================================================
# 1. CHARGEMENT ET NETTOYAGE DES DONNEES
# ============================================================

chemin_gps = f"data/{saison}/DonneesGPSPropres.xlsx"

df_gps = pd.read_excel(chemin_gps)

# Nettoyage des noms de colonnes
df_gps.columns = (
    df_gps.columns
    .astype(str)
    .str.replace("\ufeff", "", regex=False)
    .str.replace("\xa0", " ", regex=False)
    .str.strip()
)

# Nettoyage des valeurs textuelles
for col in ["Type", "MD", "Player Name"]:
    if col in df_gps.columns:
        df_gps[col] = df_gps[col].astype("string").str.strip()

# Vérification des colonnes indispensables
colonnes_obligatoires = [
    "Type",
    "Date",
    "MD",
    "Player Name",
    "Duration (min)"
]

colonnes_manquantes = [
    c for c in colonnes_obligatoires
    if c not in df_gps.columns
]

if colonnes_manquantes:

    st.error(
        f"Colonnes manquantes dans le fichier GPS : "
        f"{colonnes_manquantes}"
    )

    with st.expander("Voir les colonnes réellement détectées"):
        st.write([repr(c) for c in df_gps.columns])

    st.stop()

# Conversion des dates et durées
df_gps["Date"] = pd.to_datetime(
    df_gps["Date"], errors="coerce"
)

df_gps["Duration (min)"] = pd.to_numeric(
    df_gps["Duration (min)"], errors="coerce"
)


# ============================================================
# 2. RECUPERATION DES POSTES
# ============================================================

df_infos = pd.read_excel(
    f"data/{saison}/Informations joueurs.xlsx"
)

df_infos.columns = (
    df_infos.columns
    .astype(str)
    .str.replace("\xa0", " ", regex=False)
    .str.strip()
)

df_postes = (
    df_infos[["Nom du joueur", "Poste"]]
    .dropna(subset=["Nom du joueur"])
    .drop_duplicates(subset=["Nom du joueur"])
)

df_gps = df_gps.merge(
    df_postes,
    left_on="Player Name",
    right_on="Nom du joueur",
    how="left"
)


# ============================================================
# 3. INDICATEURS GPS
# ============================================================

indicateurs_gps = [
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

# On conserve uniquement les indicateurs présents
indicateurs_gps = [
    c for c in indicateurs_gps if c in df_gps.columns
]

# Conversion numérique
for col in indicateurs_gps:
    df_gps[col] = pd.to_numeric(
        df_gps[col], errors="coerce"
    )


# ============================================================
# 4. FONCTIONS DE COMPARAISON ET COLORATION
# ============================================================

def couleur_ecart(ecart):

    if pd.isna(ecart):
        return ""

    if ecart > 15:
        return "background-color: #16834A; color: white;"

    elif ecart > 5:
        return "background-color: #65B985; color: black;"

    elif ecart >= -5:
        return "background-color: #B5DDBF; color: black;"

    elif ecart >= -15:
        return "background-color: #F0A04B; color: black;"

    else:
        return "background-color: #D94B4B; color: white;"


def creer_tableau_comparatif(
    df_joueur,
    df_reference,
    coloration=True
):

    resultats = []

    for indicateur in indicateurs_gps:

        valeur_joueur = df_joueur[indicateur].mean()

        moyenne_reference = df_reference[indicateur].mean()

        if (
            pd.notna(valeur_joueur)
            and pd.notna(moyenne_reference)
            and moyenne_reference != 0
        ):

            ecart = (
                (valeur_joueur - moyenne_reference)
                / moyenne_reference
            ) * 100

        else:
            ecart = float("nan")

        resultats.append({
            "Indicateur": indicateur,
            "Valeur joueur": valeur_joueur,
            "Moyenne référence": moyenne_reference,
            "Écart (%)": ecart
        })

    tableau = pd.DataFrame(resultats)

    def appliquer_couleurs(row):

        styles = [""] * len(row)

        if coloration and pd.notna(row["Écart (%)"]):

            position = row.index.get_loc("Valeur joueur")

            styles[position] = couleur_ecart(
                row["Écart (%)"]
            )

        return styles

    styled = (
        tableau.style
        .apply(appliquer_couleurs, axis=1)
        .format({
            "Valeur joueur": "{:.2f}",
            "Moyenne référence": "{:.2f}",
            "Écart (%)": "{:+.1f} %"
        }, na_rep="—")
    )

    return styled


# ============================================================
# 5. LEGENDE DES COULEURS
# ============================================================

def afficher_legende():

    st.markdown("**Légende des écarts à la moyenne**")

    c1, c2, c3, c4, c5 = st.columns(5)

    couleurs = [
        ("#16834A", "> +15 %", "white"),
        ("#65B985", "+5 à +15 %", "black"),
        ("#B5DDBF", "-5 à +5 %", "black"),
        ("#F0A04B", "-15 à -5 %", "black"),
        ("#D94B4B", "< -15 %", "white")
    ]

    for colonne, (couleur, texte, police) in zip(
        [c1, c2, c3, c4, c5],
        couleurs
    ):

        with colonne:

            st.markdown(
                f"""
                <div style="
                    background-color:{couleur};
                    color:{police};
                    padding:8px 3px;
                    text-align:center;
                    border-radius:5px;
                    font-size:12px;
                    font-weight:600;
                ">
                    {texte}
                </div>
                """,
                unsafe_allow_html=True
            )


# ============================================================
# 6. GPS ENTRAINEMENTS
# ============================================================

st.header("🏃 GPS – Entraînements")

df_entrainements = df_gps[
    df_gps["Type"].str.lower() == "entrainement"
].copy()

dates_disponibles = sorted(
    df_entrainements["Date"].dropna().unique(),
    reverse=True
)

if len(dates_disponibles) > 0:

    dates_labels = {
        pd.Timestamp(d).strftime("%d/%m/%Y"): pd.Timestamp(d)
        for d in dates_disponibles
    }

    date_choisie = st.selectbox(
        "Sélectionner une date d'entraînement",
        list(dates_labels.keys()),
        key="gps_date_entrainement"
    )

    date_selectionnee = dates_labels[date_choisie]

    # Toutes les données de la séance
    df_seance = df_entrainements[
        df_entrainements["Date"] == date_selectionnee
    ].copy()

    # Données du joueur
    df_joueur_seance = df_seance[
        df_seance["Player Name"] == joueur_choisi
    ]

    # Référence : tous les joueurs de la séance
    df_reference_seance = df_seance.copy()

    if not df_joueur_seance.empty:

        nb_joueurs = df_reference_seance[
            "Player Name"
        ].nunique()

        st.caption(
            f"Référence : moyenne des {nb_joueurs} joueurs "
            f"enregistrés sur la séance du {date_choisie}."
        )

        tableau_entrainement = creer_tableau_comparatif(
            df_joueur_seance,
            df_reference_seance,
            coloration=True
        )

        st.dataframe(
            tableau_entrainement,
            use_container_width=True,
            hide_index=True
        )

        afficher_legende()

        st.caption(
            "Comparaison individuelle avec la moyenne "
            "de l'ensemble des joueurs sur cette séance."
        )

    else:

        st.warning(
            "Aucune donnée GPS disponible pour ce joueur "
            "à cette date."
        )

else:

    st.info("Aucune donnée d'entraînement disponible.")


# ============================================================
# 7. GPS MATCHS
# ============================================================

st.divider()

st.header("⚽ GPS – Matchs")

# Uniquement les matchs MD = M
df_matchs = df_gps[
    df_gps["MD"].str.upper() == "M"
].copy()

matchs_disponibles = sorted(
    df_matchs["Type"].dropna().unique().tolist(),
    reverse=True
)

if len(matchs_disponibles) > 0:

    match_choisi = st.selectbox(
        "Sélectionner un match",
        matchs_disponibles,
        key="gps_match_selection"
    )

    # Données du match sélectionné
    df_match_selectionne = df_matchs[
        df_matchs["Type"] == match_choisi
    ].copy()

    # Données du joueur sélectionné
    df_joueur_match = df_match_selectionne[
        df_match_selectionne["Player Name"] == joueur_choisi
    ]

    if not df_joueur_match.empty:

        # Récupération du poste
        poste_joueur = (
            df_joueur_match["Poste"]
            .dropna()
        )

        if poste_joueur.empty:

            st.warning(
                "Impossible de récupérer le poste du joueur "
                "dans Informations joueurs.xlsx."
            )

        else:

            poste_joueur = poste_joueur.iloc[0]

            # Référence : tous les matchs MD = M,
            # avec une durée strictement supérieure à 85 min,
            # pour le même poste.
            df_reference_match = df_matchs[
                (df_matchs["Duration (min)"] > 85)
                & (df_matchs["Poste"] == poste_joueur)
            ].copy()

            # Temps de jeu du joueur sur le match
            temps_jeu = df_joueur_match[
                "Duration (min)"
            ].max()

            st.caption(
                f"Poste : {poste_joueur} | "
                f"Temps de jeu : {temps_jeu:.1f} minutes"
            )

            st.caption(
                f"Référence : {len(df_reference_match)} "
                "participations de joueurs du même poste "
                "ayant joué plus de 85 minutes."
            )

            if df_reference_match.empty:

                st.warning(
                    "Aucune référence disponible pour ce poste."
                )

            else:

                # Coloration uniquement si > 85 minutes
                coloration_autorisee = (
                    pd.notna(temps_jeu) and temps_jeu > 85
                )

                if not coloration_autorisee:

                    st.info(
                        "Le joueur a joué 85 minutes ou moins. "
                        "Les données sont affichées sans coloration."
                    )

                tableau_match = creer_tableau_comparatif(
                    df_joueur_match,
                    df_reference_match,
                    coloration=coloration_autorisee
                )

                st.dataframe(
                    tableau_match,
                    use_container_width=True,
                    hide_index=True
                )

                afficher_legende()

                st.caption(
                    "Référence calculée sur l'ensemble des matchs "
                    "disponibles (MD = M), pour le même poste, "
                    "en excluant les participations de 85 minutes "
                    "ou moins."
                )

    else:

        st.warning(
            "Aucune donnée GPS disponible pour ce joueur "
            "sur ce match."
        )

else:

    st.info("Aucune donnée de match disponible.")
