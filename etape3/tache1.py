def taux_étagement (denivele,hauteur_chute):
    if denivele <= 0:
        return False

    if hauteur_chute < 0:
        return False
    else :
        taux = (hauteur_chute / denivele) * 100
        
    return taux


import numpy as np


def calcul_ecarts(profil_actuel, profil_reconstruit):

    if len(profil_actuel) != len(profil_reconstruit):
        return False

    else : 
        ecarts = np.array(profil_actuel) - np.array(profil_reconstruit)

    tableau_ecarts = np.DataFrame({"Profil actuel (m)": profil_actuel,"Profil reconstruit (m)": profil_reconstruit,"Écart (m)": ecarts})

    return tableau_ecarts


import numpy as np



def calcul_volume(ecarts, distances_cours, largeur_lit): # distance_cours=distances entre les points de mesure le long du cours d'eau
    
    ecarts = np.abs(np.array(ecarts, dtype=float))
    distances = np.array(distances, dtype=float)

    if len(ecarts) != len(distances):
        return False

    if largeur_lit <= 0:
      return False

    if len(ecarts) < 2:
        return False

    longueurs = np.diff(distances)

    if np.any(longueurs <= 0):
       return False

    volume_eau = np.sum(((ecarts[:-1] + ecarts[1:]) / 2) * longueurs) * largeur_lit
    return volume_eau


