#EVAN
import geopandas as gpd
import panda as pd
import shapely.geometry

def extraire_Lidar_Ouvrages(inventaire: gpd.GeoDataFrame, url_service_ign: str, dossier_sortie: str) -> dict:
    """RÃ©cupÃ¨re un extrait de 200m du MNT LiDAR HD pour chaque ouvrage Ã  l'aide d'une requÃªte au service web de l'IGN et enregistre les extraits au format LAS

    Parameters :
        inventaire : gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage, id, sources, type, Ã©tat, usage, hauteur de chute
        url_service_ign : str
            Adresse URL du service web de l'IGN permettant de rÃ©cupÃ©rer les donnÃ©es LiDAR
        dossier_sortie : str
            Chemin du dossier dans lequel enregistrer les fichiers LAS

    Returns :
    extraits : dict
        Dictionnaire associant chaque identifiant d'ouvrage au chemin de son fichier LAS contenant l'extrait du nuage de points LiDAR
        
        
    """
    
    pass


def tableau_ouvrages_usage(inventaire: gpd.GeoDataFrame, chemin_sortie_csv: str) -> str:
    """Permet de crÃ©er un tableau du nombre et % d'ouvrages par usage et par vallÃ©e et enregistre le tableau en CSV.

    Parameters :
        inventaire : gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage, id, sources, type, Ã©tat, usage, hauteur de chute
    chemin_sortie_csv : str
        Chemin du fichier CSV de sortie

    Returns :
        chemin_csv : str
            Chemin du fichier CSV contenant le nombre et le % d'ouvrages par usage et par vallÃ©e .
    """
    
    
    pass