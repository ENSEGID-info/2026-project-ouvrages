#Odile Courtois


##Importation des bibliothèques

import geopandas as gpd
import panda as pd
import shapely.geometry
import matplotlib.pyplot as plt

## Définitions des fonctions

def creation_inven(chemin_BDTOPO : str, chemin_ROE : str) -> gpd.GeoDataFrame:
    """Permet de créer un inventaire unique des ouvrages.

    Parameters :
        chemin_BDTOPO : str
            Chemin du shape file BDTOPO
        chemin_ROE : str
            Chemin du shape file ROE

    Returns :
        inventaire : gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage, id, sources, type, état, usage, hauteur de chute

    """
    pass



def carte_colore(inventaire : gpd.GeoDataFrame) -> plt.figure :
    """Permet de créer une carte des ouvrages colorés selon leur usage

    Parameters :
        inventaire :  gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage, id, sources, type, état, usage, hauteur de chute

    Returns :
        carte :  plt.figure
            Carte des ouvrages colorés selon leur usage
    """
    pass