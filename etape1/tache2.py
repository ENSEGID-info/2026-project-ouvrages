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

        
inventaire_ouvrages=gpd.read_file("H:/TD_info/shapefiles/shapefiles")
print(inventaire_ouvrages.columns) 
print(inventaire_ouvrages.head())
inventaire_ouvrages.plot()
plt.show()
# def comparaison_source1(inventaire_ouvrages): #programme si odile précise d'où viennent les infos, sinon les cherche moi...
#     bd_topo=0
#     roe=0
#     les_deux=0
#     for ligne in inventaire_ouvrages:
#         source=colonne[1]
#         if "BD_TOPO" in source and "ROE" in source:
#             les_deux+=1
#         elif "BD TOPO" in source:
#             bd_topo+=1
#         elif "ROE" in source:
#             roe+=1
#     comparaison=pd.DataFrame({"source":["BD TOPO seulement", "ROE seulement","les deux"],"nb_ouvrages":[bd_topo, roe, les_deux]})
#     return comparaison


print(inventaire_ouvrages.columns.tolist())


def figure_hauteur_de_chute(inventaire_ouvrages): #col ou ligne vont dépendre du sens du tableaude l'inventaire d'Odile. 
    for colonne in inventaire_ouvrages:
        usage=colonne[0]
        hauteur_chute=colonne[1]
        figure=plt.figure(usage,hauteur_chute)
        plt.xlabel("Usage de l'ouvrage")
        plt.ylabel("Hauteur de chaute (en m)")
        plt.title("Hauteur de chaute (en m) en fonction de l'usage de l'ouvrage")
    return figure


import matplotlib.pyplot as plt

def figure_hauteur_de_chute1(inventaire_ouvrages):
    figure = plt.figure()
    usages = []
    hauteurs = []
    for colonne in inventaire_ouvrages:
        usage = colonne[0]
        hauteur_chute = colonne[1]
        usages.append(usage)
        hauteurs.append(hauteur_chute)
    plt.bar(usages, hauteurs)
    plt.xlabel("Usage de l'ouvrage")
    plt.ylabel("Hauteur de chute (en m)")
    plt.title("Hauteur de chute en fonction de l'usage de l'ouvrage")
    plt.show()
    return figure



def figure_hauteur_de_chute2(inventaire_ouvrages):
    figure = plt.figure()
    # Récupération des données
    usages = inventaire_ouvrages["usage"]
    hauteurs = pd.to_numeric(inventaire_ouvrages["hauteur de"],errors="coerce")
    # Suppression des valeurs manquantes
    donnees_valides = hauteurs.notna() & (hauteurs >= 0)
    usages = usages[donnees_valides]
    hauteurs = hauteurs[donnees_valides]
    # Création du graphique
    plt.bar(usages, hauteurs)
    plt.xlabel("Usage de l'ouvrage")
    plt.ylabel("Hauteur de chute (en m)")
    plt.title("Hauteur de chute en fonction de l'usage de l'ouvrage")
    plt.show()
    return figure



def taux_donnes(inventaire_ouvrages):
    tableau = []
    nom = ["source", "type", "état", "usage", "hauteur de"]
    total=len(inventaire_ouvrages)
    for colonne in nom:
        nb=0
        for index,ouvrage in inventaire_ouvrages.iterrows(): #parcourir les lignes d'un dataframe
            valeur = ouvrage[colonne]
            if valeur != "" or valeur== "-9999" or valeur == "inconnu":
                nb+=1
            if total > 0:
                pourcentage = ((total - nb) / total) * 100
            else:
                pourcentage = 0
    tableau.append([colonne, total, nb, pourcentage])
    taux = gpd.GeoDataFrame(taux,geometry=geometries,crs=inventaire_ouvrages.crs)
    for i in range(len(taux)):
        geometries.append(inventaire_ouvrages.geometry.iloc[0])
    taux.to_file("taux_donnees.shp",driver="ESRI Shapefile",encoding="UTF-8")
    return taux





# def f:
#     tableau = []
#     nom = ["source", "type", "état", "usage", "hauteur de"]
#     total = len(inventaire_ouvrages)
#     for colonne in nom:
#         nb = 0
#         for index, ouvrage in inventaire_ouvrages.iterrows():
#             valeur = ouvrage[colonne]
#             if valeur == "" or valeur == "-9999" or valeur == "inconnu" or valeur is None:
#                 nb += 1
#         if total > 0:
#             pourcentage = ((total - nb) / total) * 100
#         else:
#             pourcentage = 0
#         tableau.append([colonne,total,nb,round(pourcentage, 2)])
#     taux = pd.DataFrame(tableau,columns=["colonne","total","valeurs_manquantes","taux_de_donnees"])
#     geometries = []
#     for i in range(len(taux)):
#         x = inventaire_ouvrages.iloc[i]["X"]
#         y = inventaire_ouvrages.iloc[i]["Y"]
#         taux = gpd.GeoDataFrame(taux,geometry=geometries,crs=inventaire_ouvrages.crs)
#         taux.to_file("taux_donnees.shp",driver="ESRI Shapefile",encoding="UTF-8")
#     return taux
    

def comparaison_source1(inventaire_ouvrages):
    bd_topo = 0
    roe = 0
    les_deux = 0
    for index, ligne in inventaire_ouvrages.iterrows():
        source = ligne["source"]
        if "BD_TOPO" in source and "ROE" in source:
            les_deux += 1
        elif "BD_TOPO" in source or "BD TOPO" in source:
            bd_topo += 1
        elif "ROE" in source:
            roe += 1
    comparaison = pd.DataFrame({ "source": ["BD TOPO seulement","ROE seulement","Les deux"],"nb_ouvrages": [bd_topo,roe,les_deux]})
    return comparaison



def taux_donnes2(inventaire_ouvrages):
    tableau = []
    nom = ["source", "type", "état", "usage", "hauteur de"]
    total = len(inventaire_ouvrages)
    for colonne in nom:
        nb = 0
        for index, ouvrage in inventaire_ouvrages.iterrows():
            valeur = ouvrage[colonne]
            if pd.isna(valeur) or str(valeur).strip() in ["", "-9999", "inconnu"]:
                nb += 1
        # Calcul du pourcentage après la boucle des ouvrages
        if total > 0:
            pourcentage = ((total - nb) / total) * 100
        else:
            pourcentage = 0
        # Ajouter les résultats pour chaque colonne
        tableau.append([colonne, total, nb, pourcentage])
    # Création du DataFrame
    taux = pd.DataFrame(
        tableau,
        columns=["colonne", "total", "valeurs_manquantes", "taux_de_donnees"])
    # Récupération des géométries
    geometries = []
    for i in range(len(taux)):
        geometries.append(inventaire_ouvrages.geometry.iloc[0])
    # Création du GeoDataFrame
    taux = gpd.GeoDataFrame(taux,geometry=geometries,crs=inventaire_ouvrages.crs)
    # Export
    taux.to_file("taux_donnees.shp",driver="ESRI Shapefile",encoding="UTF-8")
    return taux

