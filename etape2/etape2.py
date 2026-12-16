"""Étape 2 : traitement ou analyse des données.

Ce fichier enchaîne les tâches du sous-groupe 2.
Renommez tache1.py, tache2.py, tache3.py selon ce qu'ils font,
et mettez à jour les imports ci-dessous.
"""

from .tache1 import enregistrer_bassins, lire_inventaire, lire_cours_eau_principaux, filtrer_ouvrages_sur_cours_eau, mesurer_toutes_hauteurs, tracer_comparaison_hauteurs
from .tache2 import ROE_maj, extraire_profil_en_long, placer_ouvrages_sur_profil
from .tache3 import calculer_moyenne


def etape2_main(donnees):
    """Exécute l'étape 2 et renvoie les résultats sous forme de dictionnaire."""
    
    chemin_hydro = "H:\\TD_info\\donnees\\donnees_originales\\BDTOPO\\BDTOPO\\HYDROGRAPHIE\\TRONCON_HYDROGRAPHIQUE.shp"
    chemin_roe = "H:\\TD_info\\donnees\\SANDRE-EAU-FRANCE\\SANDRE-EAU-FRANCE\\ObstEcoul_FXX-shp"
    chemin_bd = "H:\\TD_info\\donnees\\BDTOPO\\BDTOPO\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO\\1_DONNEES_LIVRAISON_2026-09-00210\\BDT_3-5_SHP_LAMB93_D064_ED2026-09-15\\BATI\\CONSTRUCTION_LINEAIRE.shp"
    chemin_rge = ""
    chemin_invent_MNT = "H:\\TD_info\\donnees\\donnees_calculees\\sorties_SG1\\inventaire_ouvrages_avec_mnt.shp"
    
    
    
    print("Exécution de l'étape 2...")
    
    
    hauteurs = mesurer_toutes_hauteurs()
    cours_eau = lire_cours_eau_principaux()
    ROE_modif = ROE_maj(chemin_roe, hauteurs)
    tableau_profil, figure = extraire_profil_en_long(chemin_rge, cours_eau)
    ouvrages_profil, graphique_profil = placer_ouvrages_sur_profil(tableau_profil, chemin_invent_MNT, cours_eau)
    
    
    return tableau_profil, ouvrages_profil
