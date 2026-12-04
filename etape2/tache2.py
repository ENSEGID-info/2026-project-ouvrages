# -*- coding: utf-8 -*-
"""
Projet Ouvrages - Sous-groupe 2
Tâche 2 : profil en long actuel des cours d'eau principaux
"""

import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString


def lire_cours_eau_principaux(chemin_bdtopo: str,
                              chemin_bassin: str) -> gpd.GeoDataFrame:
    """Sélectionne les cours d'eau principaux de la BD TOPO dans un bassin.

    Parameters
    ----------
    chemin_bdtopo : str
        Chemin des tronçons hydrographiques de la BD TOPO (lignes, Lambert 93).
    chemin_bassin : str
        Chemin du contour du bassin versant (polygone, Lambert 93).

    Returns
    -------
    cours_eau : gpd.GeoDataFrame
        Une ligne fusionnée par cours d'eau principal, orientée de l'amont
        vers l'aval, colonnes nom_cours_eau et longueur_m.
    """
    pass


def extraire_profil_en_long(chemin_mnt: str, cours_eau: LineString,
                            pas_m: float) -> pd.DataFrame:
    """Extrait le profil en long d'un cours d'eau sur le MNT.

    Parameters
    ----------
    chemin_mnt : str
        Chemin du RGE ALTI 5 m (.asc, Lambert 93, altitudes en m).
    cours_eau : LineString
        Tracé du cours d'eau, orienté de l'amont vers l'aval (Lambert 93).
    pas_m : float
        Distance entre deux points du profil (m).

    Returns
    -------
    profil : pd.DataFrame
        Colonnes distance_exutoire_m, x, y (Lambert 93) et z_m (altitude).
    """
    pass


def placer_ouvrages_sur_profil(profil: pd.DataFrame,
                               comparaison: gpd.GeoDataFrame,
                               cours_eau: LineString,
                               distance_max_m: float) -> pd.DataFrame:
    """Projette chaque ouvrage sur le cours d'eau et donne sa position.

    Parameters
    ----------
    profil : pd.DataFrame
        Sortie de extraire_profil_en_long.
    comparaison : gpd.GeoDataFrame
        Sortie de comparer_hauteurs.
    cours_eau : LineString
        Tracé du cours d'eau (Lambert 93).
    distance_max_m : float
        Distance maximale entre l'ouvrage et le cours d'eau pour le garder (m).

    Returns
    -------
    ouvrages_profil : pd.DataFrame
        Colonnes id_ouvrage, distance_exutoire_m, z_m, hauteur_retenue_m,
        triées de l'amont vers l'aval.
    """
    pass