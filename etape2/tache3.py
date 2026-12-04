# -*- coding: utf-8 -*-
"""
Projet Ouvrages - Sous-groupe 2
Tâche 3 : profil reconstruit sans ouvrages, figures et export
"""

import numpy as np
import pandas as pd


def calculer_pente_moyenne(profil: pd.DataFrame, distance_debut_m: float,
                           distance_fin_m: float) -> float:
    """Calcule la pente moyenne du lit entre deux distances à l'exutoire.

    Parameters
    ----------
    profil : pd.DataFrame
        Sortie de extraire_profil_en_long.
    distance_debut_m : float
        Distance à l'exutoire du début du tronçon (m).
    distance_fin_m : float
        Distance à l'exutoire de la fin du tronçon (m).

    Returns
    -------
    pente : float
        Pente moyenne du tronçon (m/m, positive vers l'aval).
    """
    pass


def delimiter_zones_influencees(profil: pd.DataFrame,
                                ouvrages_profil: pd.DataFrame,
                                distance_pente_m: float) -> np.ndarray:
    """Repère les points du profil influencés par un ouvrage.

    Parameters
    ----------
    profil : pd.DataFrame
        Sortie de extraire_profil_en_long.
    ouvrages_profil : pd.DataFrame
        Sortie de placer_ouvrages_sur_profil.
    distance_pente_m : float
        Longueur de lit sur laquelle on calcule la pente naturelle (m).

    Returns
    -------
    masque : np.ndarray
        Tableau de booléens, de la longueur du profil : True si le point
        est influencé par un ouvrage.
    """
    pass


def reconstruire_profil(profil: pd.DataFrame,
                        masque: np.ndarray) -> pd.DataFrame:
    """Reconstruit le profil sans ouvrages par interpolation linéaire.

    Parameters
    ----------
    profil : pd.DataFrame
        Sortie de extraire_profil_en_long.
    masque : np.ndarray
        Sortie de delimiter_zones_influencees.

    Returns
    -------
    profils : pd.DataFrame
        Colonnes distance_exutoire_m, x, y, z_actuel_m, z_reconstruit_m,
        influence (bool).
    """
    pass


def tracer_profils(profils: pd.DataFrame, ouvrages_profil: pd.DataFrame,
                   nom_cours_eau: str, chemin_figure: str) -> None:
    """Superpose profil actuel, profil reconstruit et position des ouvrages.

    Parameters
    ----------
    profils : pd.DataFrame
        Sortie de reconstruire_profil.
    ouvrages_profil : pd.DataFrame
        Sortie de placer_ouvrages_sur_profil.
    nom_cours_eau : str
        Nom du cours d'eau (titre de la figure).
    chemin_figure : str
        Chemin du fichier image à enregistrer (.png).

    Returns
    -------
    None
    """
    pass


def exporter_resultats(profils: pd.DataFrame, ouvrages_profil: pd.DataFrame,
                       nom_cours_eau: str, dossier_sortie: str) -> None:
    """Enregistre les profils et les ouvrages en CSV pour le sous-groupe 3.

    Parameters
    ----------
    profils : pd.DataFrame
        Sortie de reconstruire_profil.
    ouvrages_profil : pd.DataFrame
        Sortie de placer_ouvrages_sur_profil.
    nom_cours_eau : str
        Nom du cours d'eau (utilisé dans le nom des fichiers).
    dossier_sortie : str
        Dossier où écrire les fichiers (CSV, séparateur ;, décimale .,
        UTF-8, avec en-tête).

    Returns
    -------
    None
    """
    pass