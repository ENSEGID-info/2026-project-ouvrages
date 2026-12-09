import numpy as np
import pandas as pd


def taux_étagement(denivele, hauteur_chute):
    """
    Calcule le taux d'étagement d'un cours d'eau en pourcentage.

    Paramètres
    ----------
    denivele : float ou int
        Dénivelé total du cours d'eau, en mètres.

    hauteur_chute : float ou int
        Hauteur totale des chutes d'eau, en mètres.

    Returns
    -------
    float ou bool
        Retourne le taux d'étagement en pourcentage.
        Retourne False si le dénivelé est inférieur ou égal à 0
        ou si la hauteur de chute est négative.
    """

    if denivele <= 0:
        return False

    if hauteur_chute < 0:
        return False
    else:
        taux = (hauteur_chute / denivele) * 100

    return taux


def calcul_ecarts(profil_actuel, profil_reconstruit):
    """
    Calcule les écarts entre un profil actuel et un profil reconstruit.

    Paramètres
    ----------
    profil_actuel : list ou array
        Liste ou tableau contenant les altitudes du profil actuel,
        exprimées en mètres.

    profil_reconstruit : list ou array
        Liste ou tableau contenant les altitudes du profil reconstruit,
        exprimées en mètres.

    Returns
    -------
    pandas.DataFrame ou bool
        Retourne un DataFrame contenant :
        - Le profil actuel (m).
        - Le profil reconstruit (m).
        - L'écart entre les deux profils (m).

        Retourne False si les deux profils n'ont pas la même longueur.
    """

    if len(profil_actuel) != len(profil_reconstruit):
        return False

    else:
        ecarts = np.array(profil_actuel) - np.array(profil_reconstruit)

    tableau_ecarts = pd.DataFrame({
        "Profil actuel (m)": profil_actuel,
        "Profil reconstruit (m)": profil_reconstruit,
        "Écart (m)": ecarts
    })

    return tableau_ecarts


def calcul_volume(ecarts, distances_cours, largeur_lit):
    """
    Calcule le volume estimé à partir des écarts entre deux profils
    et des distances entre les points de mesure.

    Le calcul repose sur la méthode des trapèzes pour estimer
    la surface de la zone concernée, multipliée par la largeur du lit.

    Paramètres
    ----------
    ecarts : list ou array
        Liste ou tableau contenant les écarts entre les profils,
        exprimés en mètres.

    distances_cours : list ou array
        Liste ou tableau contenant les distances cumulées entre
        les points de mesure le long du cours d'eau, en mètres.

    largeur_lit : float ou int
        Largeur moyenne du lit du cours d'eau, en mètres.
        Cette valeur doit être strictement positive.

    Returns
    -------
    float ou bool
        Retourne le volume estimé en mètres cubes (m³).

        Retourne False si :
        - Le nombre d'écarts et de distances est différent.
        - La largeur du lit est inférieure ou égale à 0.
        - Le nombre de points est inférieur à 2.
        - Les distances entre les points ne sont pas strictement croissantes.
    """

    ecarts = np.abs(np.array(ecarts, dtype=float))
    distances = np.array(distances_cours, dtype=float)

    if len(ecarts) != len(distances):
        return False

    if largeur_lit <= 0:
        return False

    if len(ecarts) < 2:
        return False

    longueurs = np.diff(distances)

    if np.any(longueurs <= 0):
        return False

    volume_eau = np.sum(
        ((ecarts[:-1] + ecarts[1:]) / 2) * longueurs) * largeur_lit

    return volume_eau

