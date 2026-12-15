# -*- coding: utf-8 -*-
"""
Projet Ouvrages - Sous-groupe 2
Tâche 2 : mise à jour du ROE et profil en long actuel
"""

import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString, Point
import topotoolbox as tt
import matplotlib.pyplot as plt   # pour créer et enregistrer les figures .png


# =============================================================================
# PARAMÈTRES (modifiables)
# =============================================================================

SEUIL_RIVIERE_M2 = 1000000   # aire drainée minimale d'un pixel de rivière (m2)
TOLERANCE_TRACE_M = 50       # écart max entre la rivière du MNT et la BD TOPO (m)
DISTANCE_MAX_M = 50          # écart max entre un ouvrage et la rivière (m)

# réseau de rivières déjà calculé pour un MNT (évite de le recalculer)
RESEAUX_CALCULES = {}


# =============================================================================
# 3. MODIFICATION DU ROE
# =============================================================================

def ROE_maj(ROE: gpd.GeoDataFrame,
            hauteurs: pd.DataFrame) -> gpd.GeoDataFrame:
    """Ajoute lorsqu'elle n'y est pas, dans le ROE la hauteur mesurée avec le LiDAR pour chaque ouvrage.

    Parameters
    ----------
    ROE : gpd.GeoDataFrame
        Sortie de lire_inventaire (contient id et haut_chute_ROE).
    hauteurs : pd.DataFrame
        Sortie de mesurer_toutes_hauteurs (contient id et haut_lidar).

    Returns
    -------
    ROE_modifie : gpd.GeoDataFrame
        Tableau avec les hauteurs de chute : colonnes du ROE plus haut_lidar,
        haut_maj (m, ROE ou à défaut LiDAR) et source_haut (ROE, LiDAR ou
        aucune).
    """
    print("\n--- Mise à jour du ROE ---")

    # Étape 1 : on ajoute la hauteur LiDAR à chaque ouvrage du ROE
    ROE_modifie = ROE.merge(hauteurs[["id", "haut_lidar"]], on="id", how="left")

    # Étape 2 : hauteur mise à jour = ROE, et LiDAR quand le ROE est vide
    ROE_modifie["haut_maj"] = ROE_modifie["haut_chute_ROE"]
    vide = ROE_modifie["haut_maj"].isna()
    ROE_modifie.loc[vide, "haut_maj"] = ROE_modifie.loc[vide, "haut_lidar"].abs()

    # Étape 3 : on note d'où vient chaque hauteur
    ROE_modifie["source_haut"] = "aucune"
    ROE_modifie.loc[ROE_modifie["haut_chute_ROE"].notna(), "source_haut"] = "ROE"
    ROE_modifie.loc[vide & ROE_modifie["haut_lidar"].notna(), "source_haut"] = "LiDAR"

    print(f"Ouvrages : {len(ROE_modifie)}")
    print(f"Hauteur venant du ROE   : {(ROE_modifie['source_haut'] == 'ROE').sum()}")
    print(f"Hauteur ajoutée (LiDAR) : {(ROE_modifie['source_haut'] == 'LiDAR').sum()}")
    print(f"Toujours sans hauteur   : {(ROE_modifie['source_haut'] == 'aucune').sum()}")
    return ROE_modifie


# =============================================================================
# 4. PROFIL EN LONG ACTUEL (RGE ALTI 5 m)
# =============================================================================

def extraire_profil_en_long(chemin_mnt: str, cours_eau: LineString) -> tuple:
    """Extrait le profil en long d'un cours d'eau sur le MNT à l'aide de la fonction plotdz de topotoolbox pour chaque cours d'eaux principaux.

    Parameters
    ----------
    chemin_mnt : str
        Chemin du RGE ALTI 5 m (.asc ou .tif, Lambert 93, altitudes en m).
    cours_eau : LineString
        Tracé du cours d'eau de la BD TOPO (Lambert 93).

    Returns
    -------
    tableau_profil : pd.DataFrame
        Colonnes distance_exutoire_m, x, y (Lambert 93) et z_m (altitude),
        de l'amont vers l'aval.
    figure : plt.Figure
        Courbe du profil en long tracée avec plotdz.
    """
    print("\n--- Extraction du profil en long ---")

    # Étape 1 : lecture du MNT et réseau de rivières (calculé une seule fois)
    if chemin_mnt not in RESEAUX_CALCULES:
        print("Lecture du MNT et calcul des écoulements (peut prendre du temps)...")
        mnt = tt.read_tif(chemin_mnt)
        mnt.z[mnt.z < -500] = np.nan          # valeurs vides du MNT
        flux = tt.FlowObject(mnt)
        reseau = tt.StreamObject(flux, units="m2", threshold=SEUIL_RIVIERE_M2)
        RESEAUX_CALCULES[chemin_mnt] = (mnt, reseau)
    mnt, reseau = RESEAUX_CALCULES[chemin_mnt]
    print(f"Pixels de rivière dans le MNT : {len(reseau.x)}")

    # Étape 2 : on garde les pixels de rivière proches du tracé BD TOPO
    pixels = gpd.GeoSeries(gpd.points_from_xy(reseau.x, reseau.y))
    proches = (pixels.distance(cours_eau) <= TOLERANCE_TRACE_M).to_numpy()
    print(f"Pixels à moins de {TOLERANCE_TRACE_M} m du tracé : {proches.sum()}")
    riviere = reseau.subgraph(proches)

    # Étape 3 : branche principale (la plus longue) de ce morceau de réseau
    riviere = riviere.klargestconncomps(1).trunk()
    print(f"Pixels de la branche principale : {len(riviere.x)}")

    # Étape 4 : tableau du profil (distance à l'exutoire, x, y, altitude)
    tableau_profil = pd.DataFrame({
        "distance_exutoire_m": riviere.distance(),
        "x": riviere.x,
        "y": riviere.y,
        "z_m": riviere.ezgetnal(mnt)})
    tableau_profil = tableau_profil.sort_values("distance_exutoire_m",
                                                ascending=False)
    tableau_profil = tableau_profil.reset_index(drop=True)
    print(f"Longueur du profil : {tableau_profil['distance_exutoire_m'].max():.0f} m")
    print(f"Altitude amont : {tableau_profil['z_m'].iloc[0]:.1f} m, "
          f"aval : {tableau_profil['z_m'].iloc[-1]:.1f} m")

    # Étape 5 : courbe avec plotdz (distance en km)
    figure, ax = plt.subplots(figsize=(12, 5))
    riviere.plotdz(mnt, ax=ax, dunit="km", color="tab:blue")
    ax.invert_xaxis()                       # amont à gauche, aval à droite
    ax.set_xlabel("Distance à l'exutoire (km)")
    ax.set_ylabel("Altitude (m)")
    ax.set_title("Profil en long actuel")
    ax.grid(True, alpha=0.3)

    return tableau_profil, figure


def placer_ouvrages_sur_profil(tableau_profil: pd.DataFrame,
                               inventaire: gpd.GeoDataFrame,
                               cours_eau: LineString,
                               distance_max_m: float) -> tuple:
    """Projette chaque ouvrage sur le cours d'eau et donne sa position pour chaque cours d'eaux principaux.

    Parameters
    ----------
    tableau_profil : pd.DataFrame
        Sortie de extraire_profil_en_long.
    inventaire : gpd.GeoDataFrame
        Sortie de lire_inventaire.
    cours_eau : LineString
        Tracé du cours d'eau (Lambert 93).
    distance_max_m : float
        Distance maximale entre l'ouvrage et le cours d'eau pour le garder (m).

    Returns
    -------
    ouvrages_profil : pd.DataFrame
        Colonnes id, distance_exutoire_m, z_m.
    graphique_profil : plt.Figure
        Courbe du cours d'eau d'amont en aval de l'altitude en fonction de la
        distance à l'exutoire, avec les ouvrages.
    """
    print("\n--- Placement des ouvrages sur le profil ---")

    # Étape 1 : ouvrages assez proches du cours d'eau
    distances = inventaire.geometry.distance(cours_eau)
    proches = inventaire[distances <= distance_max_m]
    print(f"Ouvrages à moins de {distance_max_m} m du cours d'eau : "
          f"{len(proches)} sur {len(inventaire)}")

    # Étape 2 : pour chaque ouvrage, le point du profil le plus proche
    points_profil = gpd.GeoSeries(gpd.points_from_xy(tableau_profil["x"],
                                                     tableau_profil["y"]))
    lignes = []
    for _, ouvrage in proches.iterrows():
        ecarts = points_profil.distance(ouvrage.geometry)
        i = ecarts.idxmin()
        distance_exutoire = tableau_profil.loc[i, "distance_exutoire_m"]
        z = tableau_profil.loc[i, "z_m"]
        print(f"   {ouvrage['id']} : à {distance_exutoire:.0f} m de l'exutoire, "
              f"z = {z:.1f} m")
        lignes.append({"id": ouvrage["id"],
                       "distance_exutoire_m": distance_exutoire,
                       "z_m": z})

    # Étape 3 : tableau trié de l'amont vers l'aval
    ouvrages_profil = pd.DataFrame(lignes,
                                   columns=["id", "distance_exutoire_m", "z_m"])
    ouvrages_profil = ouvrages_profil.sort_values("distance_exutoire_m",
                                                  ascending=False)
    ouvrages_profil = ouvrages_profil.reset_index(drop=True)

    # Étape 4 : courbe du profil avec les ouvrages
    graphique_profil, ax = plt.subplots(figsize=(12, 5))
    ax.plot(tableau_profil["distance_exutoire_m"] / 1000, tableau_profil["z_m"],
            color="tab:blue", label="Profil actuel")
    ax.scatter(ouvrages_profil["distance_exutoire_m"] / 1000,
               ouvrages_profil["z_m"], color="red", edgecolor="black",
               marker="v", s=60, zorder=3,
               label=f"Ouvrages ({len(ouvrages_profil)})")
    ax.invert_xaxis()
    ax.set_xlabel("Distance à l'exutoire (km)")
    ax.set_ylabel("Altitude (m)")
    ax.set_title("Profil en long actuel et ouvrages")
    ax.grid(True, alpha=0.3)
    ax.legend()

    return ouvrages_profil, graphique_profil
