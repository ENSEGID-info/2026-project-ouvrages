"""Étape 3 : résultats ou affichage final.

Ce fichier enchaîne les tâches du sous-groupe 3.
Renommez tache1.py, tache2.py, tache3.py selon ce qu'ils font,
et mettez à jour les imports ci-dessous.
"""

from .tache1 import charger_surfaces_eau, orienter_depuis_exutoire, largeur_le_long, completer_largeurs, largeurs_cours_eau, largeur_a_distance, volume_stocke
from .tache2 import BD_TOPO, volume_vallée, part_bassin


def etape3_main(resultats):
    """Exécute l'étape 3 : affiche et sauvegarde les résultats."""
    print("Exécution de l'étape 3...")
    volume_stocke = volume_stocke()
