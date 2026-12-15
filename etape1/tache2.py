#Marlyse

# def figure_hauteur_de_chute (inventaire : gpd.GeoDataFrame) -> plt.figure :
#     """Permet de créer une figure de la hauteur de chute selon l'usage

#     Parameters :
#         inventaire : gpd.GeoDataFrame
#             Tableau contenant pour chaque ouvrage, id, sources, type, état, usage, hauteur de chute

#     Returns :
#         figure : plt.figure
#             Figure reprÃ©sentant la rÃ©partition des hauteurs de chute (en mètres) en fonction de l'usage des ouvrages
#     """
#     pass


# def comparaison_source(inventaire : gpd.GeoDataFrame) -> pd.DataFrame :
#     """Permet de savoir le nombre d'ouvrage dans BD TOPO, ROE, les deux ou dont les infos sont diffÃ©rentes selon la source.

#     Parameters :
#         inventaire : gpd.GeoDataFrame
#             Tableau contenant pour chaque ouvrage, id, sources, type, état, usage, hauteur de chute

#     Returns :
#         comparaison : pd.DataFrame
#             Tableau comptant les ouvrages prÃ©sents dans ROE, BD TOPO, les deux, ou dont les infos sont différentes

#    """


# def taux_donnees(inventaire: gpd.GeoDataFrame) -> pd.DataFrame :
#     """Â¨Permet de créer un tableau contenant le % d'ouvrages possÃ©dant une donnÃ©e pour chaque type d'information (type, état, usage, hauteur de chute...)

#     Parameters :
#         inventaire : gpd.GeoDataFrame
#             Tableau contenant pour chaque ouvrage, id, sources, type, Ã©tat, usage, hauteur de chute

#     Returns :
#         taux : pd.DataFrame
#             Tableau contenant pour chaque type d'information, le nombre et le % d'ouvrages possÃ©dant une donnée
#     """
#     pass
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import csv 

        
inventaire_ouvrages=gpd.read_file("H:/TD_info/Inventaire odile")
print(inventaire_ouvrages.columns) 
print(inventaire_ouvrages.head())
inventaire_ouvrages.plot()
plt.show()


print(inventaire_ouvrages.columns.tolist())


def comparaison_source(inventaire_ouvrages):
    bd_topo = 0
    roe = 0
    les_deux = 0
    for index, ligne in inventaire_ouvrages.iterrows():
        source = ligne["source"]
        if "BD" in source and "ROE" in source:
            les_deux += 1
        elif "BD" in source or "BD TOPO" in source:
            bd_topo += 1
        elif "ROE" in source:
            roe += 1
    comparaison = pd.DataFrame({ "source": ["BD TOPO seulement","ROE seulement","Les deux"],"nb_ouvrages": [bd_topo,roe,les_deux]})
    return comparaison



def taux_donnes(inventaire_ouvrages):
    tableau = []
    nom = ["source", "nature", "etat", "usage", "haut_chute"]
    total = len(inventaire_ouvrages)
    for colonne in nom:
        nb = 0
        for index, ouvrage in inventaire_ouvrages.iterrows():
            valeur = ouvrage[colonne]
            if pd.isna(valeur) or str(valeur).strip() in ["", "-9999", "inconnu"]:
                nb += 1
        if total > 0: # Calcul du pourcentage après la boucle des ouvrages
            pourcentage = ((total - nb) / total) * 100
        else:
            pourcentage = 0 # Ajouter les résultats pour chaque colonne
        tableau.append([colonne, total, nb, pourcentage])
    taux = pd.DataFrame(tableau,columns=["colonne", "total", "valeurs_manquantes", "taux_de_donnees"]) # Création du DataFrame
    geometries = []
    for i in range(len(taux)): # Récupération des cooedonnées
        geometries.append(inventaire_ouvrages.geometry.iloc[0])
    taux = gpd.GeoDataFrame(taux,geometry=geometries,crs=inventaire_ouvrages.crs) # Création du GeoDataFrame
    taux.to_file("taux_donnees.shp",driver="ESRI Shapefile",encoding="UTF-8") # Exporter
    return taux

print(inventaire_ouvrages["haut_chute"])


def figure_hauteur_de_chute4(inventaire_ouvrages):
    figure = plt.figure(figsize=(22, 6))
    usages = []
    hauteurs = []
    for index, ouvrage in inventaire_ouvrages.iterrows():
        usage = str(ouvrage["usage"]).strip()
        hauteur_chute = pd.to_numeric(
            str(ouvrage["haut_chute"]).replace(",", "."),
            errors="coerce")
        if usage not in ["-9999", "", "inconnu", "nan"] and pd.notna(hauteur_chute) and hauteur_chute >= 0:
            usages.append(usage)
            hauteurs.append(hauteur_chute)
    plt.bar(usages, hauteurs, width=0.5)
    plt.xlabel("Usage de l'ouvrage")
    plt.ylabel("Hauteur de chute (en m)")
    plt.title("Hauteur de chute en fonction de l'usage de l'ouvrage")
    plt.tight_layout()
    plt.show()
    return figure