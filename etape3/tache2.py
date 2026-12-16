# Barry_Abdoul
import geopandas as gpd
import topotoolbox as tt
import numpy as np
import rasterio



def BD_TOPO(chemin_BD_TOPO, chemin_MNT):  
    """
    La fonction extrait la surface d'eau en amont de l'ouvrage et la surface 
    d'eau du bassin versant total
    Sortie :  et la .

    Parameters
    ----------
    chemin_BD_TOPO : string
        chemin vers la base de donnée Topo

    Returns
    -------
    surface_eau_amont_ouvrage : float
        surface d'eau en amont de l'ouvrage
    surface_eau_bassin_versant : float
        surface d'eau du bassin versant total
    """

    zones = gpd.read_file(chemin_BD_TOPO)

    print(zones.columns)
    print(zones.crs)

    # Surface totale des zones en eau
    surface_eau_bassin_versant = zones.geometry.area.sum()

    # Charger le MNT
    dem = tt.read_tif(chemin_MNT)
    print("Dimensions du MNT :", dem.shape)

    # Réseau d'écoulement
    flow = tt.FlowObject(dem)

    # Position de l'ouvrage (à modifier)
    point_ouvrage = np.zeros(dem.shape, dtype=bool)
    ligne = dem.shape[0] // 2
    colonne = dem.shape[1] // 2
    
    point_ouvrage[ligne, colonne] = True

    # Calcul de la zone amont
    point_ouvrage = flow.grid(point_ouvrage)
    zone_amont = flow.dependencemap(point_ouvrage)

    print("MNT :", dem.shape)
    print("Zone amont calculée !")

    return surface_eau_bassin_versant




def volume_vallée(volume_stocké : float):
    """
    La fonction somme le volume d'eau stocké derrière chaque ouvrage

    Parameters
    ----------
    volume_stocké : float
        somme sur l'ensemble des ouvrages du cours d'eau
    

    Returns
    -------
    sum : float
    """
    return sum(volume_stocké)
    
    
    
def part_bassin (surface_eau_ouvrage : float, surface_eau_bassin : float):
    """
    La fonction calcule la part de chaque ouvrage dans le bassin versant total

    Parameters
    ----------
    surface_eau_ouvrage : float
        
    surface_eau_bassin : float
       La fonction calcule la part de chaque ouvrage dans le bassin versant total 

    Returns
    -------
    (surface_eau_ouvrage/surface_eau_bassin)*100 : float
    """
    return (surface_eau_ouvrage/surface_eau_bassin)*100
    
chemin_BD_TOPO = "H:\\AD\TD_info\\donnees\\donnees_originales\\BDTOPO\\BDTOPO\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO\\1_DONNEES_LIVRAISON_2026-09-00210\\BDT_3-5_SHP_LAMB93_D064_ED2026-09-15\\HYDROGRAPHIE"
chemin_MNT = "C:\\Users\\abarry007\\Downloads\\Ouvrages (1)\\Ouvrages\\donnees_fausses\\sorties_SG2\\ObstEcoul_FXX-shp\\mnt_ossau.tif"
surface_eau_bassin_versant = BD_TOPO(chemin_BD_TOPO,chemin_MNT)

    
    




