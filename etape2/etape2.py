"""Étape 2 : traitement ou analyse des données.

Ce fichier enchaîne les tâches du sous-groupe 2.
Renommez tache1.py, tache2.py, tache3.py selon ce qu'ils font,
et mettez à jour les imports ci-dessous.
"""

from .tache1 import (enregistrer_bassins, ensemble_Ossau, ensemble_Soule,
                     CHEMIN_TABLEAU, CHEMIN_FIGURE,
                     CHEMIN_TABLEAU_SOULE, CHEMIN_FIGURE_SOULE)

# Tâches 2 et 3 : à décommenter quand elles seront prêtes
# from .tache2 import ROE_maj, extraire_profil_en_long, placer_ouvrages_sur_profil
# from .tache3 import distance_plat, profil_sans_ouvrage, superpose_profils, traiter_vallee


# >>> À COMPLÉTER : fichier des bassins versants (plusieurs entités) et dossier
# où enregistrer un shapefile par bassin (le dossier doit déjà exister)
CHEMIN_BASSINS_VERSANTS = r"H:\TD_info\donnees\bassins_versants.shp"
DOSSIER_BASSINS = r"H:\TD_info\donnees"


def etape2_main(donnees):
    """Exécute l'étape 2 et renvoie les résultats sous forme de dictionnaire."""
    print("Exécution de l'étape 2...")

    # Tâche 1, partie 1 : un shapefile par bassin versant
    # (leurs noms doivent correspondre à CHEMIN_BASSIN et CHEMIN_BASSIN_SOULE
    # de tache1.py : vérifiez les chemins affichés)
    chemins_bassins = enregistrer_bassins(CHEMIN_BASSINS_VERSANTS, DOSSIER_BASSINS)

    # Tâche 1, partie 2 : hauteurs de chute LiDAR et comparaison avec le ROE,
    # bassin par bassin (chaque fonction enregistre son tableau et sa figure)
    ensemble_Ossau()
    ensemble_Soule()

    # Tâches 2 et 3 : à compléter
    # traiter_vallee(chemin_invent_MNT, chemin_hydro, chemin_bassin, chemin_rge, dossier_sortie)

    print("\nÉtape 2 terminée.")
    return {"bassins": chemins_bassins,
            "tableau_Ossau": CHEMIN_TABLEAU,
            "figure_Ossau": CHEMIN_FIGURE,
            "tableau_Soule": CHEMIN_TABLEAU_SOULE,
            "figure_Soule": CHEMIN_FIGURE_SOULE}
