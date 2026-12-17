# -*- coding: utf-8 -*-
"""
Created on Wed Dec 16 21:45:03 2026

@author: irisp
"""


import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import matplotlib.pyplot as plt
from shapely.geometry import LineString
from shapely.ops import linemerge


CHEMIN_INVENTAIRE = r"H:\TD_info\donnees\inventaire_ouvrages_avec_mnt.shp"
CHEMIN_BDTOPO = [r"H:\TD_info\donnees\donnees_originales\BDTOPO\BDTOPO\HYDROGRAPHIE\TRONCON_HYDROGRAPHIQUE.shp"]
CHEMIN_BASSIN = r"H:\TD_info\donnees\bassin_1_Ossau_Oloron.shp"
CHEMIN_TABLEAU = r"H:\TD_info\donnees\donnees_calculees\sorties_SG2\hauteurs_chute_Ossau.csv"
CHEMIN_FIGURE = r"H:\TD_info\donnees\donnees_calculees\sorties_SG2\comparaison_hauteurs_Ossau.png"
CHEMIN_BASSIN_SOULE = r"H:\TD_info\donnees\bassin_2_Saison_Mauleon_SteEngrace_Licq.shp"
CHEMIN_TABLEAU_SOULE = r"H:\TD_info\donnees\donnees_calculees\sorties_SG2\hauteurs_chute_Soule.csv"
CHEMIN_FIGURE_SOULE = r"H:\TD_info\donnees\donnees_calculees\sorties_SG2\comparaison_hauteurs_Soule.png"

# Paramètres de mesure
DISTANCE_M = 5.0            # longueur lue de chaque côté de l'ouvrage (< 100 m)
PAS_M = 1.0                  # un point d'altitude tous les PAS_M mètres
MARGE_M = 2.0                # zone ignorée juste autour de l'ouvrage (la marche elle-même)
DISTANCE_MAX_OUVRAGE_M = 30  # un ouvrage trop loin d'un cours d'eau est ignoré
LONGUEUR_MIN_COURS_EAU_M = 5000  # en dessous, le cours d'eau n'est pas "principal"


def enregistrer_bassins(chemin_shp, dossier_sortie, champ_nom="nom"):
    """Regroupe les entités qui se touchent ou se chevauchent, fusionne
    chaque groupe en un seul bassin et enregistre chaque bassin dans son
    propre shapefile, dans le dossier `dossier_sortie` (qui doit exister).
    """
    ensemble_bassin = gpd.read_file(chemin_shp)

    # Étape 1 : on regroupe les unités en contact
    geoms = ensemble_bassin.geometry.values # récupèrer la géométire des bassins
    groupe = list(range(len(ensemble_bassin))) #liste qui numéro les unités

    for i in range(len(ensemble_bassin)):
        for j in range(i + 1, len(ensemble_bassin)):
            if geoms[i].intersects(geoms[j]):
                groupe[j] = groupe[i] #si deux groupes se touchent, alors ils ont le même numéro

    ensemble_bassin["numero_bassin"] = groupe #ajouter une colonne avec le numéro du bassin

    # Étape 2 : on fusionne les groupes et on les enregistre au format shp
    chemins = []
    for numero, (_, sous) in enumerate(ensemble_bassin.groupby("numero_bassin"), start=1):
    #for numero, groupe in enumerate(ensemble_bassin.groupby("numero_bassin"), start=1):
        #sous = groupe[1]
        fusion = sous.geometry.union_all()
        bassin = gpd.GeoDataFrame({"nom": ["+".join(sous[champ_nom])],
                                   "nb_entites": [len(sous)],
                                   "aire_km2": [round(fusion.area / 1e6, 2)],},
                                  geometry=[fusion],crs=ensemble_bassin.crs,)
        nom_fichier = "_".join(sous[champ_nom]).replace(" ", "_")
        chemin = f"{dossier_sortie}/bassin_{numero}_{nom_fichier}.shp"
        bassin.to_file(chemin, encoding="utf-8")
        chemins.append(chemin)
        print(f"Bassin {numero} ({len(sous)} entité(s)) -> {chemin}")

    return chemins

def lire_inventaire(chemin_inventaire: str) -> gpd.GeoDataFrame:
    """Lit l'inventaire des ouvrages produit par le sous-groupe 1.

    Parameters
    ----------
    chemin_inventaire : str
        Chemin du shapefile de l'inventaire (points, Lambert 93).

    Returns
    -------
    inventaire : gpd.GeoDataFrame
        Un point par ouvrage, colonnes id, type, etat, usage,
        haut_chute_ROE, chemin_lidar.
    """
    print("\n--- Lecture de l'inventaire ---")

    # Étape 1 : lecture du fichier
    inventaire = gpd.read_file(chemin_inventaire)
    print(f"Nombre d'ouvrages lus : {len(inventaire)}")
    print(f"Colonnes : {list(inventaire.columns)}")

     # Étape 1bis : un shapefile coupe les noms de colonnes à 10 caractères,
    # on remet les noms complets utilisés dans le reste du script
    inventaire = inventaire.rename(columns={"haut_chute": "haut_chute_ROE",
                                        "chemin_mnt": "chemin_lidar"})
    # Étape 2 : vérification des colonnes dont on a besoin
    colonnes_attendues = ["id","haut_chute_ROE","chemin_lidar"]
    for colonne in colonnes_attendues:
        if colonne not in inventaire.columns:
            print(f"ATTENTION : colonne '{colonne}'  absente de l'inventaire !")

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
    chemins = chemin_bdtopo

    liste_troncons = []
    for chemin in chemins:
        fichier = gpd.read_file(chemin).to_crs("EPSG:2154")
        print(f"{chemin} : {len(fichier)} tronçons")
        liste_troncons.append(fichier)

    # Rassemblement des fichiers en un seul tableau
    troncons = liste_troncons[0].copy()
    print(liste_troncons)


    # Étape 2 : lecture du bassin, un seul polygone
    bassin = gpd.read_file(chemin_bassin).to_crs("EPSG:2154") # je pense que on peut enlever le lambert 
    bassin_union = bassin.geometry.union_all()

    
    colonne_nom = "NOM_C_EAU" # colonne du nom du cours d'eau

    # On garde les tronçons nommés
    troncons = troncons[troncons[colonne_nom].notna()]
    troncons = troncons[troncons[colonne_nom].astype(str).str.strip() != ""] # c'est deux lignes supprime tous les cours d'eau qui n'ont pas de nom car ils ne sont pas principaux
    print(f"Tronçons nommés : {len(troncons)}")

    # Étape 4 : on garde ceux qui touchent le bassin
    troncons = troncons[troncons.intersects(bassin_union)].copy()
    print(f"Tronçons dans le bassin : {len(troncons)}")

    # Étape 5 : découpage à la limite du bassin
    troncons["geometry"] = troncons.geometry.intersection(bassin_union)
    troncons = troncons[~troncons.geometry.is_empty].copy()

    
    troncons = troncons.explode(index_parts=False) # transforme en lignes simples (linestring)
    print(f"Tronçons après découpage : {len(troncons)}")

    # Étape 7 : fusion des tronçons de même nom
    resultats = []
    for nom, groupe in troncons.groupby(colonne_nom):
        lignes = list(groupe.geometry)   # tronçons du même nom
        fusion = linemerge(lignes)

        # Si le cours d'eau reste en plusieurs morceaux, on garde le plus long
        if fusion.geom_type == "MultiLineString":
            fusion = max(fusion.geoms, key=lambda ligne: ligne.length)

        resultats.append({"nom_cours_eau": nom,"longueur_m": fusion.length,"geometry": fusion})

    cours_eau = gpd.GeoDataFrame(resultats, geometry="geometry", crs="EPSG:2154")
    print(f"Cours d'eau nommés : {len(cours_eau)}")

    # Étape 8 : on garde les cours d'eau "principaux"
    cours_eau = cours_eau[cours_eau["longueur_m"] >= LONGUEUR_MIN_COURS_EAU_M]
    cours_eau = cours_eau.reset_index(drop=True) #renumerote correctement les index 
    print(f"Cours d'eau principaux (>= {LONGUEUR_MIN_COURS_EAU_M} m) : {len(cours_eau)}")
    print(cours_eau[["nom_cours_eau", "longueur_m"]].head(len(cours_eau)))

    return cours_eau

def lire_cours_eau_principaux_Soule(chemin_bdtopo: str,
                              chemin_bassin_Soule: str) -> gpd.GeoDataFrame:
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
    chemins = chemin_bdtopo

    liste_troncons = []
    for chemin in chemins:
        fichier = gpd.read_file(chemin).to_crs("EPSG:2154")
        print(f"{chemin} : {len(fichier)} tronçons")
        liste_troncons.append(fichier)

    # Rassemblement des fichiers en un seul tableau
    troncons = liste_troncons[0].copy()
    print(liste_troncons)


    # Étape 2 : lecture du bassin, un seul polygone
    bassin = gpd.read_file(chemin_bassin_Soule).to_crs("EPSG:2154") # je pense que on peut enlever le lambert 
    bassin_union = bassin.geometry.union_all()

    
    colonne_nom = "NOM_C_EAU" # colonne du nom du cours d'eau

    # On garde les tronçons nommés
    troncons = troncons[troncons[colonne_nom].notna()]
    troncons = troncons[troncons[colonne_nom].astype(str).str.strip() != ""] # c'est deux lignes supprime tous les cours d'eau qui n'ont pas de nom car ils ne sont pas principaux
    print(f"Tronçons nommés : {len(troncons)}")

    # Étape 4 : on garde ceux qui touchent le bassin
    troncons = troncons[troncons.intersects(bassin_union)].copy()
    print(f"Tronçons dans le bassin : {len(troncons)}")

    # Étape 5 : découpage à la limite du bassin
    troncons["geometry"] = troncons.geometry.intersection(bassin_union)
    troncons = troncons[~troncons.geometry.is_empty].copy()

    
    troncons = troncons.explode(index_parts=False) # transforme en lignes simples (linestring)
    print(f"Tronçons après découpage : {len(troncons)}")

    # Étape 7 : fusion des tronçons de même nom
    resultats = []
    for nom, groupe in troncons.groupby(colonne_nom):
        lignes = list(groupe.geometry)   # tronçons du même nom
        fusion = linemerge(lignes)

        # Si le cours d'eau reste en plusieurs morceaux, on garde le plus long
        if fusion.geom_type == "MultiLineString":
            fusion = max(fusion.geoms, key=lambda ligne: ligne.length)

        resultats.append({"nom_cours_eau": nom,"longueur_m": fusion.length,"geometry": fusion})

    cours_eau_Soule = gpd.GeoDataFrame(resultats, geometry="geometry", crs="EPSG:2154")
    print(f"Cours d'eau nommés : {len(cours_eau_Soule)}")

    # Étape 8 : on garde les cours d'eau "principaux"
    cours_eau_Soule = cours_eau_Soule[cours_eau_Soule["longueur_m"] >= LONGUEUR_MIN_COURS_EAU_M]
    cours_eau_Soule = cours_eau_Soule.reset_index(drop=True) #renumerote correctement les index 
    print(f"Cours d'eau principaux (>= {LONGUEUR_MIN_COURS_EAU_M} m) : {len(cours_eau_Soule)}")
    print(cours_eau_Soule[["nom_cours_eau", "longueur_m"]].head(len(cours_eau_Soule)))

    return cours_eau_Soule


def filtrer_ouvrages_sur_cours_eau(inventaire: gpd.GeoDataFrame, cours_eau: gpd.GeoDataFrame, distance_max_m: float) -> gpd.GeoDataFrame:
    """Garde uniquement les ouvrages situés sur un cours d'eau principal.

    Parameters
    ----------
    inventaire : gpd.GeoDataFrame
        Sortie de lire_inventaire.
    cours_eau : gpd.GeoDataFrame
        Sortie de lire_cours_eau_principaux.
    distance_max_m : float
        Distance maximale entre l'ouvrage et le cours d'eau pour le garder (m).

    Returns
    -------
    inventaire_filtre : gpd.GeoDataFrame
        Les ouvrages de l'inventaire à moins de distance_max_m d'un cours
        d'eau principal, avec une colonne en plus : nom_cours_eau (le
        cours d'eau le plus proche).
    """
    print("\n--- Ouvrages situés sur les cours d'eau principaux ---")
    

    # Étape 1 : cours d'eau le plus proche de chaque ouvrage, et distance
    noms = []
    distances_eau = []
    for _, ouvrage in inventaire.iterrows():
        distances = cours_eau.geometry.distance(ouvrage.geometry)
        indice = distances.idxmin()
        noms.append(cours_eau.loc[indice, "nom_cours_eau"])
        distances_eau.append(distances.loc[indice])

    inventaire_filtre = inventaire.copy()
    inventaire_filtre["nom_cours_eau"] = noms

    # Étape 2 : on garde les ouvrages assez proches d'un cours d'eau
    sur_cours_eau = np.array(distances_eau) <= distance_max_m
    inventaire_filtre = inventaire_filtre[sur_cours_eau].reset_index(drop=True)

    # Étape 3 : bilan par cours d'eau
    print(f"Ouvrages gardés : {len(inventaire_filtre)} sur {len(inventaire)}") # supprimer plus tard
    print(inventaire_filtre["nom_cours_eau"].value_counts().to_string())
    
    return inventaire_filtre

def filtrer_ouvrages_sur_cours_eau_Soule(inventaire: gpd.GeoDataFrame, cours_eau_Soule: gpd.GeoDataFrame, distance_max_m: float) -> gpd.GeoDataFrame:
    """Garde uniquement les ouvrages situés sur un cours d'eau principal.

    Parameters
    ----------
    inventaire : gpd.GeoDataFrame
        Sortie de lire_inventaire.
    cours_eau : gpd.GeoDataFrame
        Sortie de lire_cours_eau_principaux.
    distance_max_m : float
        Distance maximale entre l'ouvrage et le cours d'eau pour le garder (m).

    Returns
    -------
    inventaire_filtre : gpd.GeoDataFrame
        Les ouvrages de l'inventaire à moins de distance_max_m d'un cours
        d'eau principal, avec une colonne en plus : nom_cours_eau (le
        cours d'eau le plus proche).
    """
    print("\n--- Ouvrages situés sur les cours d'eau principaux ---")
    

    # Étape 1 : cours d'eau le plus proche de chaque ouvrage, et distance
    noms = []
    distances_eau = []
    for _, ouvrage in inventaire.iterrows():
        distances = cours_eau_Soule.geometry.distance(ouvrage.geometry)
        indice = distances.idxmin()
        noms.append(cours_eau_Soule.loc[indice, "nom_cours_eau"])
        distances_eau.append(distances.loc[indice])

    inventaire_filtre_Soule = inventaire.copy()
    inventaire_filtre_Soule["nom_cours_eau"] = noms

    # Étape 2 : on garde les ouvrages assez proches d'un cours d'eau
    sur_cours_eau = np.array(distances_eau) <= distance_max_m
    inventaire_filtre_Soule = inventaire_filtre_Soule[sur_cours_eau].reset_index(drop=True)

    # Étape 3 : bilan par cours d'eau
    print(f"Ouvrages gardés : {len(inventaire_filtre_Soule)} sur {len(inventaire)}") # supprimer plus tard
    print(inventaire_filtre_Soule["nom_cours_eau"].value_counts().to_string())
    
    return inventaire_filtre_Soule


def mesurer_toutes_hauteurs(inventaire_filtre: gpd.GeoDataFrame, cours_eau: gpd.GeoDataFrame, distance_m: float) -> pd.DataFrame:
    """Mesure la hauteur de chute LiDAR de tous les ouvrages de l'inventaire.

    Parameters
    ----------
    inventaire : gpd.GeoDataFrame
        Sortie de filtes_ouvrages_sur_cours_eau
    cours_eau : gpd.GeoDataFrame
        Sortie de lire_cours_eau_principaux.
    distance_m : float
        Longueur lue de chaque côté de l'ouvrage (m), inférieure à 100 m.

    Returns
    -------
    hauteurs : pd.DataFrame
        Colonnes id et haut_lidar.
    """
    print("\n--- Mesure des hauteurs de chute sur le LiDAR ---")

    lignes_resultat = []

    for _, ouvrage in inventaire_filtre.iterrows():
        id_ouvrage = ouvrage["id"]
        nom_cours_eau = ouvrage["nom_cours_eau"]
        print(f"Ouvrage {id_ouvrage} ({nom_cours_eau})")
        hauteur = np.nan

        # Étape 1 : chemin de l'extrait LiDAR et tracé du cours d'eau
        chemin_lidar = str(ouvrage["chemin_lidar"])
        ligne_cours_eau = cours_eau.loc[cours_eau["nom_cours_eau"] == nom_cours_eau, "geometry"].iloc[0]

        # Étape 3 : mesure (try/except pour qu'une erreur n'arrête pas tout)
        try:
            # 3a : position de l'ouvrage le long du cours d'eau (distance depuis l'amont)
            position = ligne_cours_eau.project(ouvrage.geometry)
            longueur = ligne_cours_eau.length
            
             # 3b : un seul point en amont et un seul en aval de l'ouvrage
            # (distance_m = écart entre l'ouvrage et chaque point, par ex. 5 m)
            if position - distance_m < 0 or position + distance_m > longueur:
                raise ValueError("Ouvrage trop près du bout de la ligne")
            point_amont = ligne_cours_eau.interpolate(position - distance_m)
            point_aval = ligne_cours_eau.interpolate(position + distance_m)

            # 3c : lecture de l'altitude des deux points dans le MNT
            with rasterio.open(chemin_lidar) as mnt:
                altitudes = []
                for point in [point_amont, point_aval]:
                    z = float(list(mnt.sample([(point.x, point.y)]))[0][0])
                    altitudes.append(z)

            # 3d : hauteur de chute
            hauteur = altitudes[0] - altitudes[1] #  altitude_amont - altitude_aval
            print(f"   Hauteur de chute LiDAR = {hauteur:.2f} m")
        except Exception as erreur:
            print(f"   ERREUR : {erreur}")

        lignes_resultat.append({"id": id_ouvrage,"haut_lidar": hauteur})

    hauteurs = pd.DataFrame(lignes_resultat, columns=["id", "haut_lidar"])
    return hauteurs

def mesurer_toutes_hauteurs_Soule(inventaire_filtre_Soule: gpd.GeoDataFrame, cours_eau_Soule: gpd.GeoDataFrame, distance_m: float) -> pd.DataFrame:
    """Mesure la hauteur de chute LiDAR de tous les ouvrages de l'inventaire.

    Parameters
    ----------
    inventaire : gpd.GeoDataFrame
        Sortie de filtes_ouvrages_sur_cours_eau
    cours_eau : gpd.GeoDataFrame
        Sortie de lire_cours_eau_principaux.
    distance_m : float
        Longueur lue de chaque côté de l'ouvrage (m), inférieure à 100 m.

    Returns
    -------
    hauteurs : pd.DataFrame
        Colonnes id et haut_lidar.
    """
    print("\n--- Mesure des hauteurs de chute sur le LiDAR ---")

    lignes_resultat = []

    for _, ouvrage in inventaire_filtre_Soule.iterrows():
        id_ouvrage = ouvrage["id"]
        nom_cours_eau = ouvrage["nom_cours_eau"]
        print(f"Ouvrage {id_ouvrage} ({nom_cours_eau})")
        hauteur_Soule = np.nan

        # Étape 1 : chemin de l'extrait LiDAR et tracé du cours d'eau
        chemin_lidar = str(ouvrage["chemin_lidar"])
        ligne_cours_eau = cours_eau_Soule.loc[cours_eau_Soule["nom_cours_eau"] == nom_cours_eau, "geometry"].iloc[0]

        # Étape 3 : mesure (try/except pour qu'une erreur n'arrête pas tout)
        try:
            # 3a : position de l'ouvrage le long du cours d'eau (distance depuis l'amont)
            position = ligne_cours_eau.project(ouvrage.geometry)
            longueur = ligne_cours_eau.length
            
             # 3b : un seul point en amont et un seul en aval de l'ouvrage
            # (distance_m = écart entre l'ouvrage et chaque point, par ex. 5 m)
            if position - distance_m < 0 or position + distance_m > longueur:
                raise ValueError("Ouvrage trop près du bout de la ligne")
            point_amont = ligne_cours_eau.interpolate(position - distance_m)
            point_aval = ligne_cours_eau.interpolate(position + distance_m)

            # 3c : lecture de l'altitude des deux points dans le MNT
            with rasterio.open(chemin_lidar) as mnt:
                altitudes = []
                for point in [point_amont, point_aval]:
                    z = float(list(mnt.sample([(point.x, point.y)]))[0][0])
                    altitudes.append(z)

            # 3d : hauteur de chute
            hauteur_Soule = altitudes[0] - altitudes[1] #  altitude_amont - altitude_aval
            print(f"   Hauteur de chute LiDAR = {hauteur_Soule:.2f} m")
        except Exception as erreur:
            print(f"   ERREUR : {erreur}")

        lignes_resultat.append({"id": id_ouvrage,"haut_lidar": hauteur_Soule})

    hauteurs_Soule = pd.DataFrame(lignes_resultat, columns=["id", "haut_lidar"])
    return hauteurs_Soule


def tracer_comparaison_hauteurs(inventaire: gpd.GeoDataFrame,hauteurs: pd.DataFrame,chemin_figure: str) -> None:
    """Trace la hauteur ROE en fonction de la hauteur LiDAR (avec y = x).

    Parameters
    ----------
    inventaire : gpd.GeoDataFrame
        Sortie de lire_inventaire (contient id et haut_chute_ROE).
    hauteurs : pd.DataFrame
        Sortie de mesurer_toutes_hauteurs (id et haut_lidar).
    chemin_figure : str
        Chemin du fichier image à enregistrer (.png).

    Returns
    -------
    None
    """
    print("\n--- Figure de comparaison ROE / LiDAR ---")

    # Étape 2 : jointure des deux hauteurs sur id_ouvrage
    donnees = inventaire[["id", "haut_chute_ROE"]].merge(hauteurs[["id", "haut_lidar"]], on="id", how="left")
    print(f"Ouvrages dans l'inventaire : {len(inventaire)}")
    print(f"Lignes après jointure      : {len(donnees)}")

    # Étape 3 : comptage des hauteurs disponibles
    nombre_total = len(donnees)
    nb_roe = donnees["haut_chute_ROE"].notna().sum()
    nb_lidar = donnees["haut_lidar"].notna().sum()
    for col in ["haut_lidar", "haut_chute_ROE"]:
        donnees[col] = pd.to_numeric(
        donnees[col].astype(str).str.replace(",", ".", regex=False).str.strip(),errors="coerce",)

    donnees = donnees.dropna(subset=["haut_lidar", "haut_chute_ROE"]) # supprimer les colonnes où il n'y a pas les deux colonnes
    nb_les_deux = len(donnees)

    print(f"Ouvrages avec hauteur ROE   : {nb_roe} sur {nombre_total} " f"({100 * nb_roe / nombre_total:.1f} %)")
    print(f"Ouvrages avec hauteur LiDAR : {nb_lidar} sur {nombre_total} " f"({100 * nb_lidar / nombre_total:.1f} %)")
    print(f"Ouvrages avec les deux : {nb_les_deux} sur " f"{nombre_total} ({100 * nb_les_deux / nombre_total:.1f} %)")

    if nb_les_deux == 0:
        print("Aucun point à tracer.")
        return

    # Étape 5 : nuage de points (LiDAR en x, ROE en y)
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.scatter(donnees["haut_lidar"], donnees["haut_chute_ROE"], color="tab:blue", edgecolor="black", alpha=0.8, label=f"Ouvrages (n = {nb_les_deux})")

    # Étape 6 : droite y = x (accord parfait entre LiDAR et ROE)
    maximum = max(donnees["haut_chute_ROE"].max(),
                  donnees["haut_lidar"].max()) * 1.05
    minimum = min(0, donnees["haut_lidar"].min(),
                  donnees["haut_chute_ROE"].min())
    ax.plot([minimum, maximum], [minimum, maximum],
            color="red", linestyle="--", label="y = x")

    # Étape 7 : titres et légende
    ax.set_xlabel("Hauteur de chute LiDAR (m)")
    ax.set_ylabel("Hauteur de chute ROE (m)")
    ax.set_title("Hauteur de chute : ROE en fonction du LiDAR HD pour Ossau "
                 f"({100 * nb_les_deux / nombre_total:.0f} % des ouvrages)")
    ax.set_xlim(minimum, maximum)
    ax.set_ylim(minimum, maximum)
    ax.grid(True, alpha=0.3)
    ax.legend()

    # Étape 8 : enregistrement
    fig.savefig(chemin_figure, dpi=200, bbox_inches="tight")
    plt.show()
    print(f"\nFigure enregistrée : {chemin_figure}")

def tracer_comparaison_hauteurs_Soule(inventaire: gpd.GeoDataFrame,hauteurs_Soule: pd.DataFrame,chemin_figure_Soule: str) -> None:
    """Trace la hauteur ROE en fonction de la hauteur LiDAR (avec y = x).

    Parameters
    ----------
    inventaire : gpd.GeoDataFrame
        Sortie de lire_inventaire (contient id et haut_chute_ROE).
    hauteurs : pd.DataFrame
        Sortie de mesurer_toutes_hauteurs (id et haut_lidar).
    chemin_figure : str
        Chemin du fichier image à enregistrer (.png).

    Returns
    -------
    None
    """
    print("\n--- Figure de comparaison ROE / LiDAR ---")

    # Étape 2 : jointure des deux hauteurs sur id_ouvrage
    donnees = inventaire[["id", "haut_chute_ROE"]].merge(hauteurs_Soule[["id", "haut_lidar"]], on="id", how="left")
    print(f"Ouvrages dans l'inventaire : {len(inventaire)}")
    print(f"Lignes après jointure      : {len(donnees)}")

    # Étape 3 : comptage des hauteurs disponibles
    nombre_total = len(donnees)
    nb_roe = donnees["haut_chute_ROE"].notna().sum()
    nb_lidar = donnees["haut_lidar"].notna().sum()
    for col in ["haut_lidar", "haut_chute_ROE"]:
        donnees[col] = pd.to_numeric(
        donnees[col].astype(str).str.replace(",", ".", regex=False).str.strip(),errors="coerce",)

    donnees = donnees.dropna(subset=["haut_lidar", "haut_chute_ROE"]) # supprimer les colonnes où il n'y a pas les deux colonnes
    nb_les_deux = len(donnees)

    print(f"Ouvrages avec hauteur ROE   : {nb_roe} sur {nombre_total} " f"({100 * nb_roe / nombre_total:.1f} %)")
    print(f"Ouvrages avec hauteur LiDAR : {nb_lidar} sur {nombre_total} " f"({100 * nb_lidar / nombre_total:.1f} %)")
    print(f"Ouvrages avec les deux : {nb_les_deux} sur " f"{nombre_total} ({100 * nb_les_deux / nombre_total:.1f} %)")

    if nb_les_deux == 0:
        print("Aucun point à tracer.")
        return

    # Étape 5 : nuage de points (LiDAR en x, ROE en y)
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.scatter(donnees["haut_lidar"], donnees["haut_chute_ROE"], color="tab:blue", edgecolor="black", alpha=0.8, label=f"Ouvrages (n = {nb_les_deux})")

    # Étape 6 : droite y = x (accord parfait entre LiDAR et ROE)
    maximum = max(donnees["haut_chute_ROE"].max(),
                  donnees["haut_lidar"].max()) * 1.05
    minimum = min(0, donnees["haut_lidar"].min(),
                  donnees["haut_chute_ROE"].min())
    ax.plot([minimum, maximum], [minimum, maximum],
            color="red", linestyle="--", label="y = x")

    # Étape 7 : titres et légende
    ax.set_xlabel("Hauteur de chute LiDAR (m)")
    ax.set_ylabel("Hauteur de chute ROE (m)")
    ax.set_title("Hauteur de chute : ROE en fonction du LiDAR HD pour Soule "
                 f"({100 * nb_les_deux / nombre_total:.0f} % des ouvrages)")
    ax.set_xlim(minimum, maximum)
    ax.set_ylim(minimum, maximum)
    ax.grid(True, alpha=0.3)
    ax.legend()

    # Étape 8 : enregistrement
    fig.savefig(chemin_figure_Soule, dpi=200, bbox_inches="tight")
    plt.show()
    print(f"\nFigure enregistrée : {chemin_figure_Soule}")    

# PROGRAMME PRINCIPAL
def ensemble_Soule ():
    # 1. Lecture des cours d'eau et de l'inventaire
    inventaire = lire_inventaire(CHEMIN_INVENTAIRE)

    cours_eau_Soule = lire_cours_eau_principaux_Soule(CHEMIN_BDTOPO,CHEMIN_BASSIN_SOULE)
    # 2. Filtrage des ouvrages
    inventaire_filtre_Soule = filtrer_ouvrages_sur_cours_eau_Soule(inventaire,cours_eau_Soule,DISTANCE_MAX_OUVRAGE_M)

    # 3. Mesure des hauteurs LiDAR
    hauteurs_Soule = mesurer_toutes_hauteurs_Soule(inventaire_filtre_Soule,cours_eau_Soule,DISTANCE_M)

    # 4. Enregistrement du tableau
    hauteurs_Soule.to_csv(CHEMIN_TABLEAU_SOULE,index=False,sep=";",decimal=",", encoding="utf-8-sig")
    print(f"\nTableau enregistré : {CHEMIN_TABLEAU_SOULE}")

    # 5. Création de la figure
    chemin_figure_Soule = CHEMIN_FIGURE_SOULE
    tracer_comparaison_hauteurs_Soule(inventaire,hauteurs_Soule,CHEMIN_FIGURE_SOULE)
    print("\nTraitement de la Soule terminé.")
    
def ensemble_Ossau (): 
    inventaire = lire_inventaire(CHEMIN_INVENTAIRE)
    cours_eau = lire_cours_eau_principaux(CHEMIN_BDTOPO, CHEMIN_BASSIN)
    
    # 2. Mesure des hauteurs sur le LiDAR
    inventaire_filtre = filtrer_ouvrages_sur_cours_eau(inventaire, cours_eau, DISTANCE_MAX_OUVRAGE_M)
    hauteurs = mesurer_toutes_hauteurs(inventaire_filtre, cours_eau, DISTANCE_M)
    
    # 4. Tableau final
    chemin_tableau = CHEMIN_TABLEAU
    hauteurs.to_csv(chemin_tableau, index=False, sep=";", decimal=",", encoding="utf-8-sig")
    print(f"\nTableau enregistré : {chemin_tableau}")
    
    # 5. Figure
    chemin_figure = CHEMIN_FIGURE
    tracer_comparaison_hauteurs(inventaire, hauteurs, chemin_figure)
    
if __name__ == "__main__":

    # 1. Lecture des bassins
    enregistrer_bassins(r"H:\TD_info\donnees\bassins_versants.shp",r"H:\TD_info\donnees",)
    
    # Traitement du bassin d'Ossau-Oloron
    ensemble_Ossau()

    # Traitement du bassin de la Soule
    ensemble_Soule()

    print("\nTous les traitements sont terminés.")
    
    
    
    
    
    

    
    
    
    
    
    
    
    

    print("\nTerminé.")
    
