#Odile Courtois


##Importation des bibliothèques

import geopandas as gpd
import panda as pd
import shapely.geometry
import matplotlib.pyplot as plt

## Définitions des fonctions

def tableau_bd (chemin_BDTOPO) :   # Même modèle que tableau_roe
    """
    Récupère les colonnes intéressantes dans BD TOPO
    Dans le fichier BD TOPO, voici les colonnes présentes : ID, NATURE, NAT_DETAIL, TOPONYME, STATUT_TOP, IMPORTANCE, ETAT, DATE_CREAT, DATE_MAJ, DATE_APP, DATE_CONF, SOURCE, ID8SOURCE, ACQU_PLANI, PREC_PLANI, ACQU_ALTI, PREC_ALTI, geometry
    
    """
    je_garde = ["ID","NATURE","NAT_DETAIL","ETAT","geometry"]    

    liste_BDTOPO = gpd.read_file(chemin_BDTOPO)
    
    result_bd = gpd.GeoDataFrame()
    
    print("liste_BDTOPO",liste_BDTOPO)
    
    # Dans la colonne "NATURE", je ne garde que s'il y a le mot "Barrage", "Seuil", "seuil" ou "barrage"
    filtre_type = liste_BDTOPO["NATURE"].str.contains("barrage|seuil",case=False,na=False)

    liste_BDTOPO = liste_BDTOPO[filtre_type]
    
    
    
    # Je mets les colonnes intéressantes dans mon GeoDatafFrame vide
    result_bd = liste_BDTOPO[je_garde].copy()
    
    result_bd = result_bd.rename(columns = {"ID" : "id" ,"NATURE" : "nature", "NAT_DETAIL" : "nat_detail", "ETAT" : "etat"})
    
    
    return result_bd
    
    
    
def tableau_roe (chemin_ROE) :
    """
    Récupère les colonnes intéressantes dans le fichier ROE
    dans colonne "CdDepartem" ne garder que 64
    """
    # Liste des colonnes que je veux garder
    je_garde = ["gid", "CoordXPoin", "CoordYPoin", "CdEntiteHy", "LbTypeOuvr", "HautChutEt", "LbUsageObs", "LbEtOuvrag", "AltiPointC","geometry"]
    
    liste_ROE = gpd.read_file(chemin_ROE)
    # Je crée un GeoDataFrame vide que je vais remplir avec les colonnes qui m'intéressent
    result_roe = gpd.GeoDataFrame()
    
    print("liste_roe",liste_ROE)
    
    # Dans la colonne "CdDepartem" ne garder que 64
    liste_ROE = liste_ROE[liste_ROE["CdDepartem"] == "64"]
    # Dans la colonne "LbTypeOuvr", je ne garde que s'il y a le mot "Barrage", "Seuil", "seuil" ou "barrage"
    filtre_type = liste_ROE["LbTypeOuvr"].str.contains("barrage|seuil",case=False,na=False)

    liste_ROE = liste_ROE[filtre_type]
    
    # Je mets les colonnes intéressantes dans mon GeoDatafFrame vide
    result_roe = liste_ROE[je_garde].copy()
    
    # Je renomme les colonnes avec des noms que j'ai choisi
    result_roe = result_roe.rename(columns = {"gid" : "id", "CdEntiteHy" : "id_cours", "LbTypeOuvr" : "nature", "HautChutEt" : "haut_chute", "LbUsageObs" : "usage", "LbEtOuvrag" : "etat", "AltiPointC" : "altitude" })
    print("result_roe",result_roe)
    
    return result_roe



def creation_inven(chemin_BDTOPO : str, chemin_ROE : str, chemin_sortie_shp : str) -> str :
    """Permet de créer un inventaire unique des ouvrages.

    Parameters :
        chemin_BDTOPO : str
            Chemin du shape file BDTOPO
        chemin_ROE : str
            Chemin du shape file ROE

    Returns :
        inventaire : str
            Chemin du fichier csv de l'inventaire (tableau contenant pour chaque ouvrage, id, source, type, état, usage, hauteur de chute)

    """
    print(chemin_ROE, type(chemin_ROE))
    tab_roe = tableau_roe(chemin_ROE)
    tab_bd = tableau_bd(chemin_BDTOPO)
    
    
    # Vérification des systèmes de coordonnées
    print("CRS ROE :", tab_roe.crs)
    print("CRS BD TOPO :", tab_bd.crs)
    

    # Comparer les coordonnées pour savoir si c'est le même ouvrage
    
    SEUIL_M = 5  # distance max (m) pour considérer que c'est le même ouvrage
    
    
    # Nettoyage : géométries vides et doublons d'id
    tab_roe = tab_roe[tab_roe.geometry.notna() & ~tab_roe.geometry.is_empty].drop_duplicates(subset="id").reset_index(drop=True)
    tab_bd = tab_bd[tab_bd.geometry.notna() & ~tab_bd.geometry.is_empty].drop_duplicates(subset="id").reset_index(drop=True)

    lignes = []
    bd_utilises = set()
    
    
    
    # Appariement : pour chaque ROE, on cherche le BD TOPO le plus proche
    for i, ligne_roe in tab_roe.iterrows():
        distances = tab_bd.geometry.distance(ligne_roe.geometry)

        if len(distances) > 0 and distances.min() <= SEUIL_M:
            j = distances.idxmin()
            ligne_bd = tab_bd.loc[j]
            doublon = j in bd_utilises
            bd_utilises.add(j)
            lignes.append({
                "id": ligne_roe["id"],
                "nature": ligne_bd["nature"], 
                "nat_detail": ligne_bd["nat_detail"],
                "etat": ligne_bd["etat"],
                "source": "ROE+BDTOPO",
                "dist_m": round(distances.min(), 1), 
                "doublon": int(doublon),
                "geometry": ligne_roe.geometry,
            })
        else:
            lignes.append({
                "id": ligne_roe["id"],
                "nature": ligne_roe["nature"], 
                "nat_detail": None, 
                "etat": ligne_roe["etat"],
                "source": "ROE", 
                "dist_m": None, 
                "doublon": 0,
                "usage" : ligne_roe["usage"],
                "id_cours" : ligne_roe["id_cours"],
                "haut_chute" : ligne_roe["haut_chute"],
                "altitude" : ligne_roe["altitude"],
                "geometry": ligne_roe.geometry,
            })
    
    
    # BD TOPO jamais associés à un ROE
    for j, ligne_bd in tab_bd.iterrows():
        if j not in bd_utilises:
            lignes.append({
                "id": ligne_bd["id"],
                "nature": ligne_bd["nature"], 
                "nat_detail": ligne_bd["nat_detail"],
                "etat": ligne_bd["etat"], 
                "source": "BDTOPO",
                "dist_m": None, 
                "doublon": 0,
                "geometry": ligne_bd.geometry.centroid,
            })

    inventaire = gpd.GeoDataFrame(lignes,geometry="geometry",crs=tab_bd.crs)
    
    
    inventaire.to_file(chemin_sortie_shp, driver="ESRI Shapefile")
    return inventaire






def carte_colore(chemin_invent_MNT) -> plt.figure :
    """Permet de créer une carte des ouvrages colorés selon leur usage

    Parameters :
        inventaire :  gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage, id, source, type, état, usage, hauteur de chute

    Returns :
        carte :  plt.figure
            Carte des ouvrages colorés selon leur usage
    """
    # Lecture de l'inventaire modifié par Evan afin d'avoir seulement les 2 bassins versants
    inventaire = gpd.read_file(chemin_invent_MNT)

    # Vérification des catégories d'usage
    print(inventaire["usage"].value_counts(dropna=False))

    # Création de la figure
    fig, ax = plt.subplots(figsize=(12, 10))

    # Carte colorée selon la colonne usage
    inventaire.plot(
        ax=ax,
        column="usage",
        categorical=True,
        legend=True,
        cmap="Set1",
        markersize=12,
        edgecolor="black",
        linewidth=0.2,
        missing_kwds={
            "color": "lightgrey",
            "label": "Usage non renseigné"
        }
    )

    # Mise en forme
    ax.set_title("Inventaire des ouvrages par usage", fontsize=15)
    ax.set_axis_off()

    plt.tight_layout()
    plt.show()



chemin_invent_MNT = "H:\\TD_info\\donnees\\donnees_calculees\\sorties_SG1\\inventaire_ouvrages_avec_mnt.shp"
chemin_bd = "H:\\TD_info\\donnees\\BDTOPO\\BDTOPO\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO_3-5_TOUSTHEMES_SHP_LAMB93_D064_2026-09-15\\BDTOPO\\1_DONNEES_LIVRAISON_2026-09-00210\\BDT_3-5_SHP_LAMB93_D064_ED2026-09-15\\BATI\\CONSTRUCTION_LINEAIRE.shp"
chemin_roe = "H:\\TD_info\\donnees\\SANDRE-EAU-FRANCE\\SANDRE-EAU-FRANCE\\ObstEcoul_FXX-shp"
chemin_sortie = "H:\\TD_info\\donnees\\donnees_calculees\\sorties_SG1\\inventaire.shp"