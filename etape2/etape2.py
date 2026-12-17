"""Étape 2 : traitement ou analyse des données.

Ce fichier enchaîne les tâches du sous-groupe 2.
Renommez tache1.py, tache2.py, tache3.py selon ce qu'ils font,
et mettez à jour les imports ci-dessous.
"""

from .tache1 import enregistrer_bassins, ensemble_Ossau, ensemble_Soule
# from .tache2 import 
# from .tache3 import 



def etape2_main(donnees):
    
    """Exécute l'étape 2 et renvoie les résultats sous forme de dictionnaire."""
    
    print("Exécution de l'étape 2...")

    # Tâche 1
    enregistrer_bassins(r"H:\TD_info\donnees\bassins_versants.shp",r"H:\TD_info\donnees",)
    cours_eau, hauteurs = ensemble_Ossau()
    cours_eau_Soule, hauteurs_Soule = ensemble_Soule()

    print("\Tâche 1 terminée.")
    return {"Ossau": {"cours_eau": cours_eau, "hauteurs": hauteurs},
            "Soule": {"cours_eau": cours_eau_Soule, "hauteurs": hauteurs_Soule}}

    print("\nÉtape 2 terminée.")

