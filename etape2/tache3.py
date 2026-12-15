# -*- coding: utf-8 -*-
"""
Projet Ouvrages - Sous-groupe 2
Tâche 3 : profil reconstruit sans ouvrages, figures et tableaux pour le
sous-groupe 3. Lancer ce fichier (F5) enchaîne les tâches 1, 2 et 3.
"""

import numpy as np
import pandas as pd
from shapely.geometry import LineString
import scipy.interpolate as interp
import matplotlib.pyplot as plt   # pour créer et enregistrer les figures .png

# fonctions des tâches 1 et 2 (tache1.py et tache2.py dans le même dossier)
from tache1 import (lire_inventaire, lire_cours_eau_principaux,
                    mesurer_toutes_hauteurs, DISTANCE_M)
from tache2 import (ROE_maj, extraire_profil_en_long,
                    placer_ouvrages_sur_profil, DISTANCE_MAX_M)


# =============================================================================
# PARAMÈTRES (modifiables)
# =============================================================================

SEUIL_PLAT = 0.001           # pente sous laquelle le lit est plat (m/m)


# =============================================================================
# 1. PROFIL RECONSTRUIT SANS OUVRAGES
# =============================================================================

def distance_plat(tableau_profil: pd.DataFrame,
                  cours_eau: LineString) -> float:
    """Calcule la longueur de la retenue d'eau due au barrage pour chaque cours d'eaux principaux.

    La retenue est la plus longue partie plate du profil (pente inférieure
    à SEUIL_PLAT).

    Parameters
    ----------
    tableau_profil : pd.DataFrame
        Sortie de extraire_profil_en_long.
    cours_eau : LineString
        Tracé du cours d'eau (Lambert 93).

    Returns
    -------
    distance : float
        Distance de plat (m).
    """
    print("\n--- Longueur des parties plates (retenues) ---")
    print(f"Longueur du cours d'eau BD TOPO : {cours_eau.length:.0f} m")

    # Étape 1 : profil de l'aval vers l'amont
    profil = tableau_profil.sort_values("distance_exutoire_m")
    d = profil["distance_exutoire_m"].to_numpy()
    z = profil["z_m"].to_numpy()

    # Étape 2 : pente entre deux points voisins
    pentes = np.diff(z) / np.diff(d)
    plat = pentes < SEUIL_PLAT

    # Étape 3 : longueur de chaque suite de segments plats
    longueurs = []
    longueur = 0.0
    for i in range(len(plat)):
        if plat[i]:
            longueur = longueur + (d[i + 1] - d[i])
        else:
            if longueur > 0:
                longueurs.append(longueur)
            longueur = 0.0
    if longueur > 0:
        longueurs.append(longueur)

    # Étape 4 : on ignore les tout petits plats (bruit du MNT)
    longueurs = [l for l in longueurs if l >= 20]
    print(f"Parties plates trouvées : {len(longueurs)}")
    for l in sorted(longueurs, reverse=True)[:10]:
        print(f"   {l:.0f} m")

    if len(longueurs) == 0:
        print("Aucune partie plate : distance = 0 m")
        return 0.0
    distance = max(longueurs)
    print(f"Distance de plat retenue : {distance:.0f} m")
    return float(distance)


def profil_sans_ouvrage(tableau_profil: pd.DataFrame, hauteur: pd.DataFrame,
                        distance: float, cours_eau: LineString) -> tuple:
    """Produit une courbe et un tableau associé avec le profil en long du cours d'eau sans les ouvrages avec la fonction scipy.interpolate pour chaque cours d'eaux principaux.

    Parameters
    ----------
    tableau_profil : pd.DataFrame
        Sortie de extraire_profil_en_long.
    hauteur : pd.DataFrame
        Sortie de mesurer_toutes_hauteurs jointe à la sortie de
        placer_ouvrages_sur_profil : colonnes id, distance_exutoire_m et
        haut_lidar.
    distance : float
        Longueur de lit sur laquelle on interpole la pente naturelle avant
        l'ouvrage (m), sortie de distance_plat.
    cours_eau : LineString
        Tracé du cours d'eau (Lambert 93).

    Returns
    -------
    tableau_profil_sans_ouvrage : pd.DataFrame
        Tableau avec l'altitude des points en fonction de la distance à
        l'exutoire : colonnes distance_exutoire_m, x, y, z_actuel_m,
        z_sans_ouvrage_m, zone_ouvrage (bool) et id_ouvrage.
    graph_pente : plt.Figure
        Courbe du profil en long sans ouvrages.
    """
    print("\n--- Profil sans ouvrages ---")
    print(f"Longueur de lit retirée en amont de chaque ouvrage : {distance:.0f} m")

    # Étape 1 : profil de l'aval vers l'amont
    tableau = tableau_profil.sort_values("distance_exutoire_m")
    tableau = tableau.reset_index(drop=True)
    tableau = tableau.rename(columns={"z_m": "z_actuel_m"})
    d = tableau["distance_exutoire_m"].to_numpy()

    # Étape 2 : zone de chaque ouvrage = de l'ouvrage jusqu'à distance m en amont
    zone = np.zeros(len(tableau), dtype=bool)
    id_ouvrage = np.full(len(tableau), "", dtype=object)
    for _, ouvrage in hauteur.iterrows():
        d0 = ouvrage["distance_exutoire_m"]
        dans_zone = (d >= d0) & (d <= d0 + distance)
        zone = zone | dans_zone
        id_ouvrage[dans_zone] = ouvrage["id"]
        print(f"   {ouvrage['id']} (hauteur LiDAR {ouvrage['haut_lidar']:.2f} m) : "
              f"{dans_zone.sum()} points retirés")
    tableau["zone_ouvrage"] = zone
    tableau["id_ouvrage"] = id_ouvrage

    # Étape 3 : interpolation (scipy) entre les points hors des zones
    libres = ~zone
    print(f"Points gardés : {libres.sum()}, points recalculés : {zone.sum()}")
    fonction = interp.interp1d(d[libres], tableau["z_actuel_m"].to_numpy()[libres],
                               kind="linear", fill_value="extrapolate")
    tableau["z_sans_ouvrage_m"] = fonction(d)

    ecart = tableau["z_actuel_m"] - tableau["z_sans_ouvrage_m"]
    print(f"Écart maximal actuel - sans ouvrage : {ecart.max():.2f} m")

    # Étape 4 : retour à l'ordre amont -> aval
    tableau_profil_sans_ouvrage = tableau.sort_values("distance_exutoire_m",
                                                      ascending=False)
    tableau_profil_sans_ouvrage = tableau_profil_sans_ouvrage.reset_index(drop=True)

    # Étape 5 : courbe du profil sans ouvrages
    graph_pente, ax = plt.subplots(figsize=(12, 5))
    ax.plot(tableau_profil_sans_ouvrage["distance_exutoire_m"] / 1000,
            tableau_profil_sans_ouvrage["z_sans_ouvrage_m"],
            color="tab:orange", label="Profil sans ouvrages")
    ax.invert_xaxis()
    ax.set_xlabel("Distance à l'exutoire (km)")
    ax.set_ylabel("Altitude (m)")
    ax.set_title("Profil en long sans ouvrages")
    ax.grid(True, alpha=0.3)
    ax.legend()

    return tableau_profil_sans_ouvrage, graph_pente


def superpose_profils(tableau_profils: pd.DataFrame,
                      tableau_profil_sans_ouvrage: pd.DataFrame,
                      nom_cours_eau: str, chemin_figure: str,
                      cours_eau: LineString) -> None:
    """Superpose profil actuel, profil reconstruit et position des ouvrages pour chaque cours d'eaux principaux et enregistre les tableaux au format CSV.

    Parameters
    ----------
    tableau_profils : pd.DataFrame
        Sortie de extraire_profil_en_long.
    tableau_profil_sans_ouvrage : pd.DataFrame
        Sortie de profil_sans_ouvrage.
    nom_cours_eau : str
        Nom du cours d'eau (titre de la figure).
    chemin_figure : str
        Chemin du fichier image à enregistrer (.png). Les CSV sont enregistrés
        au même endroit (même nom, terminé par _actuel.csv et
        _sans_ouvrage.csv ; séparateur ;, décimale ., UTF-8).
    cours_eau : LineString
        Tracé du cours d'eau (Lambert 93).

    Returns
    -------
    None
    """
    print(f"\n--- Superposition des profils : {nom_cours_eau} ---")
    print(f"Longueur du cours d'eau BD TOPO : {cours_eau.length:.0f} m")

    # Étape 1 : position des ouvrages = premier point (aval) de chaque zone
    sans = tableau_profil_sans_ouvrage
    zones = sans[sans["id_ouvrage"] != ""]
    ouvrages = zones.sort_values("distance_exutoire_m").groupby("id_ouvrage").first()
    print(f"Ouvrages sur la figure : {len(ouvrages)}")

    # Étape 2 : figure
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(tableau_profils["distance_exutoire_m"] / 1000, tableau_profils["z_m"],
            color="tab:blue", label="Profil actuel")
    ax.plot(sans["distance_exutoire_m"] / 1000, sans["z_sans_ouvrage_m"],
            color="tab:orange", linestyle="--", label="Profil sans ouvrages")
    ax.scatter(ouvrages["distance_exutoire_m"] / 1000, ouvrages["z_actuel_m"],
               color="red", edgecolor="black", marker="v", s=60, zorder=3,
               label=f"Ouvrages ({len(ouvrages)})")
    ax.invert_xaxis()
    ax.set_xlabel("Distance à l'exutoire (km)")
    ax.set_ylabel("Altitude (m)")
    ax.set_title(f"Profil en long : {nom_cours_eau}")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.savefig(chemin_figure, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Figure enregistrée : {chemin_figure}")

    # Étape 3 : tableaux CSV à côté de la figure
    chemin_actuel = chemin_figure.replace(".png", "_actuel.csv")
    chemin_sans = chemin_figure.replace(".png", "_sans_ouvrage.csv")
    tableau_profils.to_csv(chemin_actuel, sep=";", decimal=".", index=False,
                           encoding="utf-8")
    sans.to_csv(chemin_sans, sep=";", decimal=".", index=False,
                encoding="utf-8")
    print(f"Tableaux enregistrés : {chemin_actuel}")
    print(f"                       {chemin_sans}")


def traiter_vallee(chemin_inventaire: str, chemin_bdtopo: list,
                   chemin_bassin: str, chemin_rgealti: str,
                   dossier_sortie: str) -> None:
    """Lance tout le traitement du sous-groupe 2 sur une vallée.

    Parameters
    ----------
    chemin_inventaire : str
        Inventaire des ouvrages du sous-groupe 1 (shapefile).
    chemin_bdtopo : list
        Tronçons hydrographiques de la BD TOPO (liste de shapefiles).
    chemin_bassin : str
        Contour du bassin versant (shapefile).
    chemin_rgealti : str
        RGE ALTI 5 m de la vallée (.asc ou .tif, un seul fichier).
    dossier_sortie : str
        Dossier où écrire tableaux et figures (doit déjà exister).

    Returns
    -------
    None
    """
    # 1. Tâche 1 : ouvrages, cours d'eau principaux et hauteurs LiDAR
    inventaire = lire_inventaire(chemin_inventaire)
    cours_eau = lire_cours_eau_principaux(chemin_bdtopo, chemin_bassin)
    hauteurs = mesurer_toutes_hauteurs(inventaire, cours_eau, DISTANCE_M)

    # 2. ROE mis à jour (noms de colonnes de 10 caractères max pour le .shp)
    roe = ROE_maj(inventaire, hauteurs)
    roe = roe.rename(columns={"haut_chute_ROE": "haut_ROE",
                              "chemin_lidar": "chemin_lid",
                              "source_haut": "src_haut"})
    roe.to_file(dossier_sortie + "\\ROE_maj.shp")
    print(f"ROE mis à jour enregistré : {dossier_sortie}\\ROE_maj.shp")

    # 3. Un profil par cours d'eau principal
    for _, riviere in cours_eau.iterrows():
        nom = riviere["nom_cours_eau"]
        ligne = riviere.geometry
        nom_fichier = nom.replace(" ", "_").replace("'", "_")
        print(f"\n================ {nom} ================")

        tableau_profil, figure = extraire_profil_en_long(chemin_rgealti, ligne)
        figure.savefig(dossier_sortie + "\\profil_actuel_" + nom_fichier + ".png",
                       dpi=200, bbox_inches="tight")
        plt.close(figure)

        ouvrages_profil, graphique = placer_ouvrages_sur_profil(
            tableau_profil, inventaire, ligne, DISTANCE_MAX_M)
        graphique.savefig(dossier_sortie + "\\profil_ouvrages_" + nom_fichier + ".png",
                          dpi=200, bbox_inches="tight")
        plt.close(graphique)

        distance = distance_plat(tableau_profil, ligne)

        hauteur = ouvrages_profil.merge(hauteurs, on="id", how="left")
        tableau_sans, graph_pente = profil_sans_ouvrage(tableau_profil, hauteur,
                                                        distance, ligne)
        graph_pente.savefig(dossier_sortie + "\\profil_sans_ouvrage_" + nom_fichier + ".png",
                            dpi=200, bbox_inches="tight")
        plt.close(graph_pente)

        superpose_profils(tableau_profil, tableau_sans, nom,
                          dossier_sortie + "\\profils_" + nom_fichier + ".png",
                          ligne)

    print("\nTerminé.")


# =============================================================================
# PROGRAMME PRINCIPAL
# =============================================================================

if __name__ == "__main__":
    from tache1 import CHEMIN_INVENTAIRE, CHEMIN_BDTOPO, CHEMIN_BASSIN

    # >>> À COMPLÉTER : MNT RGE ALTI 5 m du bassin (un seul fichier .asc ou .tif)
    CHEMIN_RGEALTI = r"H:\TD_info\donnees\donnees_originales\RGEALTI\MNT_bassin.asc"
    # >>> À COMPLÉTER : dossier des sorties (doit déjà exister)
    DOSSIER_SORTIE = r"H:\TD_info\donnees\donnees_calculees\sorties_SG2"

    traiter_vallee(CHEMIN_INVENTAIRE, CHEMIN_BDTOPO, CHEMIN_BASSIN,
                   CHEMIN_RGEALTI, DOSSIER_SORTIE)
