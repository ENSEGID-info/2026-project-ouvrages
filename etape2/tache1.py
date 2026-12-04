#IRIS
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString, Point


# 1. Lecture des donnÃ©es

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
    pass


def lire_cours_eau_principaux(chemin_bdtopo: str,
                              chemin_bassin: str) -> gpd.GeoDataFrame:
    """SÃ©lectionne les cours d'eau principaux de la BD TOPO dans un bassin.

    Parameters
    ----------
    chemin_bdtopo : str
        Chemin des tronÃ§ons hydrographiques de la BD TOPO (lignes, Lambert 93).
    chemin_bassin : str
        Chemin du contour du bassin versant (polygone, Lambert 93).

    Returns
    -------
    cours_eau : gpd.GeoDataFrame
        Une ligne fusionnÃ©e par cours d'eau principal, orientÃ©e de l'amont
        vers l'aval, colonnes nom_cours_eau et longueur_m.
    """
    pass


# 2. Hauteur de chute de chaque ouvrage (MNT LiDAR HD)

def echantillonner_altitudes(chemin_mnt: str, ligne: LineString,
                             pas_m: float) -> pd.DataFrame:
    """Lit les altitudes d'un MNT tous les pas_m mÃ¨tres le long d'une ligne.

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
        Colonnes distance_m (depuis le dÃ©but de la ligne), x, y (Lambert 93)
        et z_m (altitude, NaN hors du MNT).
    """
    pass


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
        TracÃ© du cours d'eau qui passe par l'ouvrage (Lambert 93).
    distance_m : float
        Longueur lue de chaque cÃ´tÃ© de l'ouvrage (m), infÃ©rieure Ã  100 m.

    Returns
    -------
    hauteur_chute_m : float
        Altitude amont moins altitude aval (m), NaN si non mesurable.
    """
    pass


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
        Longueur lue de chaque cÃ´tÃ© de l'ouvrage (m).

    Returns
    -------
    hauteurs : pd.DataFrame
        Colonnes id_ouvrage et hauteur_lidar_m.
    """
    pass

