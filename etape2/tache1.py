# -*- coding: utf-8 -*-
"""
Tâche 1 - Hauteurs de chute des ouvrages (bassin d'Oloron, 64)

Étapes du script :
    1. Lire l'inventaire des ouvrages (sous-groupe 1) et les cours d'eau BD TOPO
    2. Mesurer la hauteur de chute de chaque ouvrage sur son extrait LiDAR HD
    3. Comparer avec la hauteur du ROE
    4. Enregistrer le tableau (csv) et la figure (png)
"""

import os

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point
from shapely.ops import linemerge, substring


# =============================================================================
# CHEMINS ET PARAMÈTRES  (À COMPLÉTER)
# =============================================================================

# >>> À COMPLÉTER : shapefile de l'inventaire des ouvrages (sous-groupe 1)
CHEMIN_INVENTAIRE = r"H:\\TD_info\\donnees\\donnees_calculees\\sorties_SG1\\inventaire_ouvrages.shp"

# >>> À COMPLÉTER : shapefile(s) des tronçons hydrographiques de la BD TOPO.
# Un seul fichier : CHEMIN_BDTOPO = r"CHEMIN\VERS\TRONCON_HYDROGRAPHIQUE.shp"
# Plusieurs fichiers : les ajouter dans la liste (ils seront rassemblés).
CHEMIN_BDTOPO = [
    r"H:\\TD_info\\donnees\\donnees_originales\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO\\1_DONNEES_LIVRAISON_2026-09-00210\BDT_3-5_SHP_LAMB93_D064_ED2026-09-15\\BATI\\CONSTRUCTION_SURFACIQUE.shp",
    r"H:\\TD_info\\donnees\\donnees_originales\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\BDTOPO\\1_DONNEES_LIVRAISON_2026-09-00210\BDT_3-5_SHP_LAMB93_D064_ED2026-09-15\\BATI\\CONSTRUCTION_LINEAIRE.shp",
]

# >>> À COMPLÉTER : contour du bassin versant d'Oloron
CHEMIN_BASSIN = r"CHEMIN\VERS\bassin_oloron.shp"

# >>> À COMPLÉTER : dossier de sortie (tableau + figure)
DOSSIER_SORTIE = r"CHEMIN\VERS\dossier_sortie"

# >>> OPTIONNEL : dossier des extraits LiDAR, à renseigner seulement si la
# colonne "chemin_lidar" de l'inventaire contient des chemins relatifs
# (juste le nom du fichier). Laisser "" si ce sont des chemins complets.
DOSSIER_LIDAR = ""

# --- Paramètres de mesure (modifiables) ---
DISTANCE_M = 30.0            # longueur lue de chaque côté de l'ouvrage (< 100 m)
PAS_M = 1.0                  # un point d'altitude tous les PAS_M mètres
MARGE_M = 2.0                # zone ignorée juste autour de l'ouvrage (la marche elle-même)
DISTANCE_MAX_OUVRAGE_M = 50  # un ouvrage trop loin d'un cours d'eau est ignoré
LONGUEUR_MIN_COURS_EAU_M = 5000  # en dessous, le cours d'eau n'est pas "principal"

# Classes de hauteur de chute : (borne basse, borne haute, libellé)
# >>> À VÉRIFIER : les libellés doivent être EXACTEMENT ceux de la colonne
# "classe_hauteur_roe" de l'inventaire (sinon classe_coherente sera toujours False).
CLASSES_HAUTEUR = [
    (0.0, 0.5, "0-0.5"),
    (0.5, 1.0, "0.5-1"),
    (1.0, 2.0, "1-2"),
    (2.0, 5.0, "2-5"),
    (5.0, 1000.0, ">5"),
]


# =============================================================================
# 1. LECTURE DES DONNÉES
# =============================================================================

def lire_inventaire(chemin_inventaire: str) -> gpd.GeoDataFrame:
    """Lit l'inventaire des ouvrages produit par le sous-groupe 1.

    Parameters
    ----------
    chemin_inventaire : str
        Chemin du shapefile de l'inventaire (points, Lambert 93).

    Returns
    -------
    inventaire : gpd.GeoDataFrame
        Un point par ouvrage, colonnes id_ouvrage, type, etat, usage,
        hauteur_roe_m, classe_hauteur_roe, chemin_lidar.
    """
    print("\n--- Lecture de l'inventaire ---")

    # Étape 1 : lecture du fichier
    inventaire = gpd.read_file(chemin_inventaire)
    print(f"Nombre d'ouvrages lus : {len(inventaire)}")
    print(f"Colonnes : {list(inventaire.columns)}")

    # Étape 2 : vérification des colonnes dont on a besoin
    colonnes_attendues = ["id_ouvrage", "hauteur_roe_m",
                          "classe_hauteur_roe", "chemin_lidar"]
    for colonne in colonnes_attendues:
        if colonne not in inventaire.columns:
            print(f"ATTENTION : colonne '{colonne}' absente de l'inventaire !")

    # Étape 3 : passage en Lambert 93
    inventaire = inventaire.to_crs("EPSG:2154")
    print("Projection : Lambert 93 (EPSG:2154)")

    return inventaire


def lire_cours_eau_principaux(chemin_bdtopo: str,
                              chemin_bassin: str) -> gpd.GeoDataFrame:
    """Sélectionne les cours d'eau principaux de la BD TOPO dans un bassin.

    Parameters
    ----------
    chemin_bdtopo : str ou list of str
        Chemin des tronçons hydrographiques de la BD TOPO (lignes, Lambert 93).
        Peut être une liste de chemins si les tronçons sont répartis
        dans plusieurs shapefiles.
    chemin_bassin : str
        Chemin du contour du bassin versant (polygone, Lambert 93).

    Returns
    -------
    cours_eau : gpd.GeoDataFrame
        Une ligne fusionnée par cours d'eau principal, orientée de l'amont
        vers l'aval, colonnes nom_cours_eau et longueur_m.
    """
    print("\n--- Lecture des cours d'eau BD TOPO ---")

    # Étape 1 : lecture de tous les fichiers BD TOPO (un chemin ou une liste)
    if isinstance(chemin_bdtopo, str):
        chemins = [chemin_bdtopo]
    else:
        chemins = list(chemin_bdtopo)

    liste_troncons = []
    for chemin in chemins:
        fichier = gpd.read_file(chemin).to_crs("EPSG:2154")
        print(f"{os.path.basename(chemin)} : {len(fichier)} tronçons")
        liste_troncons.append(fichier)

    # Rassemblement des fichiers en un seul tableau
    troncons = pd.concat(liste_troncons, ignore_index=True)
    troncons = gpd.GeoDataFrame(troncons, geometry="geometry", crs="EPSG:2154")

    # Si les fichiers se chevauchent, on retire les tronçons en double
    if "ID" in troncons.columns:
        avant = len(troncons)
        troncons = troncons.drop_duplicates(subset="ID")
        print(f"Doublons retirés : {avant - len(troncons)}")
    print(f"Tronçons au total : {len(troncons)}")

    # Étape 2 : lecture du bassin, un seul polygone
    bassin = gpd.read_file(chemin_bassin).to_crs("EPSG:2154")
    bassin_union = bassin.geometry.union_all()

    # Étape 3 : recherche de la colonne du nom du cours d'eau
    colonne_nom = None
    # 3a : noms habituels de la BD TOPO
    for colonne in troncons.columns:
        if colonne.lower() in ["cpx_toponyme_de_cours_d_eau", "toponyme", "nom"]:
            colonne_nom = colonne
            break
    # 3b : sinon, une colonne dont le nom contient "topo" (noms tronqués du .shp)
    if colonne_nom is None:
        for colonne in troncons.columns:
            if "topo" in colonne.lower():
                colonne_nom = colonne
                break
    if colonne_nom is None:
        raise ValueError("Colonne de nom introuvable. Colonnes disponibles : "
                         f"{list(troncons.columns)}")
    print(f"Colonne du nom du cours d'eau : {colonne_nom}")

    # On garde les tronçons nommés
    troncons = troncons[troncons[colonne_nom].notna()]
    troncons = troncons[troncons[colonne_nom].astype(str).str.strip() != ""]
    print(f"Tronçons nommés : {len(troncons)}")

    # Étape 4 : on garde ceux qui touchent le bassin
    troncons = troncons[troncons.intersects(bassin_union)].copy()
    print(f"Tronçons dans le bassin : {len(troncons)}")

    # Étape 5 : découpage à la limite du bassin
    troncons["geometry"] = troncons.geometry.intersection(bassin_union)
    troncons = troncons[~troncons.geometry.is_empty].copy()

    # Étape 6 : on ne garde que les lignes simples (le découpage peut créer des points)
    troncons = troncons.explode(index_parts=False)
    troncons = troncons[troncons.geom_type == "LineString"]
    print(f"Tronçons après découpage : {len(troncons)}")

    # Étape 7 : fusion des tronçons de même nom
    resultats = []
    for nom, groupe in troncons.groupby(colonne_nom):
        lignes = list(groupe.geometry)

        # directed=True garde le sens de numérisation (amont -> aval dans la BD TOPO)
        try:
            fusion = linemerge(lignes, directed=True)
        except TypeError:
            # ancienne version de shapely : pas d'option "directed"
            fusion = linemerge(lignes)

        # Si le cours d'eau reste en plusieurs morceaux, on garde le plus long
        if fusion.geom_type == "MultiLineString":
            fusion = max(fusion.geoms, key=lambda g: g.length)

        resultats.append({"nom_cours_eau": nom,
                          "longueur_m": fusion.length,
                          "geometry": fusion})

    cours_eau = gpd.GeoDataFrame(resultats, geometry="geometry", crs="EPSG:2154")
    print(f"Cours d'eau nommés : {len(cours_eau)}")

    # Étape 8 : on garde les cours d'eau "principaux" (assez longs)
    cours_eau = cours_eau[cours_eau["longueur_m"] >= LONGUEUR_MIN_COURS_EAU_M]
    cours_eau = cours_eau.sort_values("longueur_m", ascending=False)
    cours_eau = cours_eau.reset_index(drop=True)
    print(f"Cours d'eau principaux (>= {LONGUEUR_MIN_COURS_EAU_M} m) : {len(cours_eau)}")
    print(cours_eau[["nom_cours_eau", "longueur_m"]].head(10))

    return cours_eau


# =============================================================================
# 2. HAUTEUR DE CHUTE DE CHAQUE OUVRAGE (MNT LiDAR HD)
# =============================================================================

def echantillonner_altitudes(chemin_mnt: str, ligne: LineString,
                             pas_m: float) -> pd.DataFrame:
    """Lit les altitudes d'un MNT tous les pas_m mètres le long d'une ligne.

    Parameters
    ----------
    chemin_mnt : str
        Chemin du MNT (GeoTIFF ou .asc, Lambert 93, altitudes en m).
    ligne : LineString
        Ligne le long de laquelle lire le MNT (Lambert 93).
    pas_m : float
        Distance entre deux points de lecture (m).

    Returns
    -------
    points : pd.DataFrame
        Colonnes distance_m (depuis le début de la ligne), x, y (Lambert 93)
        et z_m (altitude, NaN hors du MNT).
    """
    # Étape 1 : distances des points de lecture (0, pas, 2*pas, ... jusqu'au bout)
    longueur = ligne.length
    distances = list(np.arange(0, longueur, pas_m))
    if len(distances) == 0 or distances[-1] < longueur:
        distances.append(longueur)

    # Étape 2 : coordonnées de chaque point sur la ligne
    xs = []
    ys = []
    for d in distances:
        point = ligne.interpolate(d)
        xs.append(point.x)
        ys.append(point.y)

    # Étape 3 : lecture des altitudes dans le MNT
    altitudes = []
    with rasterio.open(chemin_mnt) as mnt:
        bornes = mnt.bounds
        valeur_vide = mnt.nodata

        for x, y in zip(xs, ys):
            # Point hors du MNT -> NaN
            hors_mnt = (x < bornes.left or x > bornes.right or
                        y < bornes.bottom or y > bornes.top)
            if hors_mnt:
                altitudes.append(np.nan)
                continue

            z = list(mnt.sample([(x, y)]))[0][0]

            # Valeur "vide" du MNT -> NaN
            if valeur_vide is not None and z == valeur_vide:
                z = np.nan
            elif z < -500:
                z = np.nan
            altitudes.append(float(z))

    # Étape 4 : tableau final
    points = pd.DataFrame({"distance_m": distances,
                           "x": xs,
                           "y": ys,
                           "z_m": altitudes})
    return points


def mesurer_hauteur_chute(chemin_lidar: str, ouvrage: Point,
                          cours_eau: LineString,
                          distance_m: float) -> float:
    """Mesure la hauteur de chute d'un ouvrage sur son extrait LiDAR HD.

    Parameters
    ----------
    chemin_lidar : str
        Chemin de l'extrait LiDAR HD de l'ouvrage (GeoTIFF, Lambert 93, m).
    ouvrage : Point
        Position de l'ouvrage (Lambert 93).
    cours_eau : LineString
        Tracé du cours d'eau qui passe par l'ouvrage (Lambert 93).
    distance_m : float
        Longueur lue de chaque côté de l'ouvrage (m), inférieure à 100 m.

    Returns
    -------
    hauteur_chute_m : float
        Altitude amont moins altitude aval (m), NaN si non mesurable.
    """
    # Étape 1 : position de l'ouvrage le long du cours d'eau
    # (distance depuis le début de la ligne, donc depuis l'amont)
    position = cours_eau.project(ouvrage)
    longueur = cours_eau.length

    # Étape 2 : début et fin de la zone lue (sans sortir de la ligne)
    debut_amont = max(0.0, position - distance_m)
    fin_aval = min(longueur, position + distance_m)

    # Étape 3 : découpage de la ligne en deux morceaux
    ligne_amont = substring(cours_eau, debut_amont, position)
    ligne_aval = substring(cours_eau, position, fin_aval)

    if ligne_amont.length == 0 or ligne_aval.length == 0:
        print("   Ouvrage en bout de ligne : mesure impossible")
        return np.nan

    # Étape 4 : lecture des altitudes de chaque côté
    altitudes_amont = echantillonner_altitudes(chemin_lidar, ligne_amont, PAS_M)
    altitudes_aval = echantillonner_altitudes(chemin_lidar, ligne_aval, PAS_M)

    # Étape 5 : on retire la zone juste autour de l'ouvrage (la marche elle-même)
    # amont : le morceau finit à l'ouvrage, on retire les derniers MARGE_M mètres
    limite_amont = ligne_amont.length - MARGE_M
    z_amont = altitudes_amont[altitudes_amont["distance_m"] <= limite_amont]["z_m"]
    # aval : le morceau commence à l'ouvrage, on retire les premiers MARGE_M mètres
    z_aval = altitudes_aval[altitudes_aval["distance_m"] >= MARGE_M]["z_m"]

    # Étape 6 : on enlève les NaN
    z_amont = z_amont.dropna()
    z_aval = z_aval.dropna()
    if len(z_amont) < 3 or len(z_aval) < 3:
        print("   Pas assez de points valides dans le MNT")
        return np.nan

    # Étape 7 : altitude amont et aval (médiane = peu sensible aux valeurs aberrantes)
    altitude_amont = float(np.median(z_amont))
    altitude_aval = float(np.median(z_aval))
    print(f"   altitude amont = {altitude_amont:.2f} m, "
          f"aval = {altitude_aval:.2f} m")

    # Étape 8 : hauteur de chute
    return altitude_amont - altitude_aval


def mesurer_toutes_hauteurs(inventaire: gpd.GeoDataFrame,
                            cours_eau: gpd.GeoDataFrame,
                            distance_m: float) -> pd.DataFrame:
    """Mesure la hauteur de chute LiDAR de tous les ouvrages de l'inventaire.

    Parameters
    ----------
    inventaire : gpd.GeoDataFrame
        Sortie de lire_inventaire.
    cours_eau : gpd.GeoDataFrame
        Sortie de lire_cours_eau_principaux.
    distance_m : float
        Longueur lue de chaque côté de l'ouvrage (m).

    Returns
    -------
    hauteurs : pd.DataFrame
        Colonnes id_ouvrage et hauteur_lidar_m.
    """
    print("\n--- Mesure des hauteurs de chute sur le LiDAR ---")

    lignes_resultat = []
    nombre_total = len(inventaire)

    for numero, (_, ouvrage) in enumerate(inventaire.iterrows(), start=1):
        id_ouvrage = ouvrage["id_ouvrage"]
        print(f"[{numero}/{nombre_total}] Ouvrage {id_ouvrage}")
        hauteur = np.nan

        # Étape 1 : cours d'eau le plus proche de l'ouvrage
        distances = cours_eau.geometry.distance(ouvrage.geometry)
        indice = distances.idxmin()
        distance_au_cours_eau = distances.loc[indice]
        nom_cours_eau = cours_eau.loc[indice, "nom_cours_eau"]

        if distance_au_cours_eau > DISTANCE_MAX_OUVRAGE_M:
            print(f"   Trop loin d'un cours d'eau principal "
                  f"({distance_au_cours_eau:.0f} m) : ignoré")
            lignes_resultat.append({"id_ouvrage": id_ouvrage,
                                    "hauteur_lidar_m": np.nan})
            continue
        print(f"   Cours d'eau : {nom_cours_eau} ({distance_au_cours_eau:.0f} m)")

        # Étape 2 : chemin de l'extrait LiDAR
        chemin_lidar = ouvrage["chemin_lidar"]
        if DOSSIER_LIDAR != "":
            chemin_lidar = os.path.join(DOSSIER_LIDAR, str(chemin_lidar))

        if not os.path.exists(str(chemin_lidar)):
            print(f"   Fichier LiDAR introuvable : {chemin_lidar}")
            lignes_resultat.append({"id_ouvrage": id_ouvrage,
                                    "hauteur_lidar_m": np.nan})
            continue

        # Étape 3 : mesure (try/except pour qu'une erreur n'arrête pas tout)
        try:
            hauteur = mesurer_hauteur_chute(chemin_lidar,
                                            ouvrage.geometry,
                                            cours_eau.loc[indice, "geometry"],
                                            distance_m)
            print(f"   Hauteur de chute LiDAR = {hauteur:.2f} m")
        except Exception as erreur:
            print(f"   ERREUR : {erreur}")

        lignes_resultat.append({"id_ouvrage": id_ouvrage,
                                "hauteur_lidar_m": hauteur})

    hauteurs = pd.DataFrame(lignes_resultat)
    nb_mesures = hauteurs["hauteur_lidar_m"].notna().sum()
    print(f"\nHauteurs mesurées : {nb_mesures} sur {nombre_total}")
    return hauteurs


# =============================================================================
# 3. COMPARAISON AVEC LE ROE
# =============================================================================

def comparer_hauteurs(inventaire: gpd.GeoDataFrame,
                      hauteurs: pd.DataFrame) -> gpd.GeoDataFrame:
    """Compare la hauteur mesurée sur le LiDAR à celle du ROE.

    Parameters
    ----------
    inventaire : gpd.GeoDataFrame
        Sortie de lire_inventaire (contient hauteur_roe_m et classe).
    hauteurs : pd.DataFrame
        Sortie de mesurer_toutes_hauteurs.

    Returns
    -------
    comparaison : gpd.GeoDataFrame
        Un point par ouvrage, colonnes id_ouvrage, hauteur_roe_m,
        classe_hauteur_roe, hauteur_lidar_m, ecart_m (LiDAR - ROE),
        classe_coherente (bool), hauteur_retenue_m (ROE ou, à défaut, LiDAR).
    """
    print("\n--- Comparaison LiDAR / ROE ---")

    # Étape 1 : on garde les colonnes utiles de l'inventaire
    colonnes = ["id_ouvrage", "hauteur_roe_m", "classe_hauteur_roe", "geometry"]
    comparaison = inventaire[colonnes].copy()

    # Étape 2 : on ajoute la hauteur LiDAR (jointure sur id_ouvrage)
    comparaison = comparaison.merge(hauteurs, on="id_ouvrage", how="left")

    # Étape 3 : écart LiDAR - ROE
    comparaison["ecart_m"] = (comparaison["hauteur_lidar_m"]
                              - comparaison["hauteur_roe_m"])

    # Étape 4 : classe de hauteur calculée avec le LiDAR
    bornes = [classe[0] for classe in CLASSES_HAUTEUR] + [CLASSES_HAUTEUR[-1][1]]
    libelles = [classe[2] for classe in CLASSES_HAUTEUR]
    classe_lidar = pd.cut(comparaison["hauteur_lidar_m"], bins=bornes,
                          labels=libelles, right=False).astype(object)

    # Étape 5 : la classe LiDAR est-elle la même que celle du ROE ?
    comparaison["classe_coherente"] = (classe_lidar
                                       == comparaison["classe_hauteur_roe"])

    # Étape 6 : hauteur retenue = ROE si elle existe, sinon LiDAR
    comparaison["hauteur_retenue_m"] = comparaison["hauteur_roe_m"].fillna(
        comparaison["hauteur_lidar_m"])

    # Étape 7 : quelques chiffres pour contrôler
    nb_roe = comparaison["hauteur_roe_m"].notna().sum()
    nb_lidar = comparaison["hauteur_lidar_m"].notna().sum()
    nb_les_deux = (comparaison["hauteur_roe_m"].notna()
                   & comparaison["hauteur_lidar_m"].notna()).sum()
    print(f"Ouvrages avec hauteur ROE   : {nb_roe}")
    print(f"Ouvrages avec hauteur LiDAR : {nb_lidar}")
    print(f"Ouvrages avec les deux      : {nb_les_deux}")
    print(f"Écart moyen LiDAR - ROE     : {comparaison['ecart_m'].mean():.2f} m")
    print(f"Écart absolu moyen          : {comparaison['ecart_m'].abs().mean():.2f} m")

    return gpd.GeoDataFrame(comparaison, geometry="geometry", crs="EPSG:2154")


def tracer_comparaison_hauteurs(comparaison: gpd.GeoDataFrame,
                                chemin_figure: str) -> None:
    """Trace la hauteur LiDAR en fonction de la hauteur ROE (avec y = x).

    Parameters
    ----------
    comparaison : gpd.GeoDataFrame
        Sortie de comparer_hauteurs.
    chemin_figure : str
        Chemin du fichier image à enregistrer (.png).

    Returns
    -------
    None
    """
    print("\n--- Figure de comparaison ---")

    # Étape 1 : on garde les ouvrages qui ont les deux hauteurs
    donnees = comparaison.dropna(subset=["hauteur_roe_m", "hauteur_lidar_m"])
    print(f"Points tracés : {len(donnees)}")
    if len(donnees) == 0:
        print("Aucun point à tracer.")
        return

    # Étape 2 : nuage de points
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.scatter(donnees["hauteur_roe_m"], donnees["hauteur_lidar_m"],
               color="tab:blue", edgecolor="black", alpha=0.8,
               label="Ouvrages")

    # Étape 3 : droite y = x (accord parfait entre ROE et LiDAR)
    maximum = max(donnees["hauteur_roe_m"].max(),
                  donnees["hauteur_lidar_m"].max()) * 1.05
    minimum = min(0, donnees["hauteur_lidar_m"].min())
    ax.plot([minimum, maximum], [minimum, maximum],
            color="red", linestyle="--", label="y = x")

    # Étape 4 : titres et légende
    ax.set_xlabel("Hauteur de chute ROE (m)")
    ax.set_ylabel("Hauteur de chute LiDAR (m)")
    ax.set_title("Hauteur de chute : LiDAR HD vs ROE (bassin d'Oloron)")
    ax.set_xlim(minimum, maximum)
    ax.set_ylim(minimum, maximum)
    ax.grid(True, alpha=0.3)
    ax.legend()

    # Étape 5 : enregistrement
    fig.savefig(chemin_figure, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Figure enregistrée : {chemin_figure}")


# =============================================================================
# PROGRAMME PRINCIPAL
# =============================================================================

if __name__ == "__main__":

    # Dossier de sortie
    os.makedirs(DOSSIER_SORTIE, exist_ok=True)

    # 1. Lecture
    inventaire = lire_inventaire(CHEMIN_INVENTAIRE)
    cours_eau = lire_cours_eau_principaux(CHEMIN_BDTOPO, CHEMIN_BASSIN)

    # 2. Mesure des hauteurs sur le LiDAR
    hauteurs = mesurer_toutes_hauteurs(inventaire, cours_eau, DISTANCE_M)

    # 3. Comparaison avec le ROE
    comparaison = comparer_hauteurs(inventaire, hauteurs)

    # 4. Tableau final
    chemin_tableau = os.path.join(DOSSIER_SORTIE, "hauteurs_chute.csv")
    comparaison.drop(columns="geometry").to_csv(chemin_tableau, index=False,
                                                sep=";", decimal=",",
                                                encoding="utf-8-sig")
    print(f"\nTableau enregistré : {chemin_tableau}")

    # 5. Figure
    chemin_figure = os.path.join(DOSSIER_SORTIE, "comparaison_hauteurs.png")
    tracer_comparaison_hauteurs(comparaison, chemin_figure)

    print("\nTerminé.")
