"""Étape 1 : lecture ou préparation des données.

Ce fichier enchaîne les tâches du sous-groupe 1.
Renommez tache1.py, tache2.py, tache3.py selon ce qu'ils font,
et mettez à jour les imports ci-dessous.
"""

from .tache1 import tableau_bd, tableau_roe, creation_inven, carte_colore
from .tache2 import comparaison_source, taux_donnes, figure_hauteur_de_chute4
from .tache3 import tableau_ouvrages_usage, extrait_mnt_lidar






def etape1_main():
    """Exécute l'étape 1 et renvoie les données préparées."""
    
    chemin_invent_MNT = "H:\\TD_info\\donnees\\donnees_calculees\\sorties_SG1\\inventaire_ouvrages_avec_mnt.shp"
    chemin_bd = "H:\\TD_info\\donnees\\BDTOPO\\BDTOPO\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO\\1_DONNEES_LIVRAISON_2026-09-00210\\BDT_3-5_SHP_LAMB93_D064_ED2026-09-15\\BATI\\CONSTRUCTION_LINEAIRE.shp"
    chemin_roe = "H:\\TD_info\\donnees\\SANDRE-EAU-FRANCE\\SANDRE-EAU-FRANCE\\ObstEcoul_FXX-shp"
    chemin_sortie = "H:\\TD_info\\donnees\\donnees_calculees\\sorties_SG1\\inventaire.shp"
    chemin_sortie_invent_bassin_csv = "H:\\TD_info\\donnees\\donnees_calculees\\sorties_SG1\\inventaire_ouvrages_vallees.csv"
    chemin_sortie_invent_bassin_shp = "H:\\TD_info\\donnees\\donnees_calculees\\sorties_SG1\\inventaire_ouvrages_vallees.shp"

    
    print("Exécution de l'étape 1...")
    inventaire = creation_inven(chemin_bd, chemin_roe, chemin_sortie)
    inventaire_vallee = tableau_ouvrages_usage(inventaire,chemin_sortie_invent_bassin_csv,chemin_sortie_invent_bassin_shp)
    inventaire_MNT = extrait_mnt_lidar(inventaire_vallee)
    carte_coloree = carte_colore(chemin_invent_MNT)
    comparaison = comparaison_source(inventaire_MNT)
    taux = taux_donnes(inventaire_MNT)
    fig_haut = figure_hauteur_de_chute4(inventaire_MNT)
    
    print("Données préparées : " + str(inventaire_MNT) + str(comparaison) + str(taux))
    return inventaire_MNT
