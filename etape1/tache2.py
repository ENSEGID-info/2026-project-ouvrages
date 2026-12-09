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
# with open("H:/TD_info/inventaire_ouvrages.csv", newline='') as csvfile:
#     inventaire_ouvrages=csv.DictReader(csvfile)


with open("H:/TD_info/inventaire_ouvrages.csv",encoding="cp1252",newline='') as f:
        inventaire_ouvrages = list(csv.DictReader(f))
        
    

def comparaison_source1(inventaire_ouvrages): #programme si odile précise d'où viennent les infos, sinon les cherche moi...
    bd_topo=0
    roe=0
    les_deux=0
    for ligne in inventaire:
        source=colonne[1]
        if "BD_TOPO" in source and "ROE" in source:
            les_deux+=1
        elif "BD TOPO" in source:
            bd_topo+=1
        elif "ROE" in source:
            roe+=1
    comparaison=pd.DataFrame({"source":["BD TOPO seulement", "ROE seulement","les deux"],"nb_ouvrages":[bd_topo, roe, les_deux]})
    return comparaison





def figure_hauteur_de_chute(inventaire_ouvrages): #col ou ligne vont dépendre du sens du tableaude l'inventaire d'Odile. 
    for colonne in inventaire:
        usage=colonne[4]
        hauteur_chute=colonne[5]
        figure=plt.figure(usage,hauteur_chute)
        plt.xlabel("Usage de l'ouvrage")
        plt.ylabel("Hauteur de chaute (en m)")
        plt.title("Hauteur de chaute (en m) en fonction de l'usage de l'ouvrage")
        return figure
    
""" 
    
def taux_donnees(inventaire_ouvrages):
    tableau=[]
    nom=["id","sources","type","état","usage","hauteur_de_chute"]
    for colonne in inventaire_ouvrages:
        nb=0
        for ligne in colonne:
            if ligne==-9999 or ligne=="inconnu":
                nb+=1
        if total>0:
            pourcentage=((total-nb)/total)*100
        else:
            pourcentage=0
            tableau.append(nom, nb, pourcentage)
            taux=pd.DataFrame(tableau)
    return taux

taux_donnees(inventaire_ouvrages)
#total=inventaire_ouvrages[colonne].sum()
"""


def taux_donnes(inventaire_ouvrages):
    tableau = []
    nom = ["sources", "type", "état", "usage", "hauteur_de_chute"]
    for colonne in nom:
        total = 0
        nb = 0
        for ouvrage in inventaire_ouvrages:
            print(colonne)
            #valeur = ouvrage[colonne]
            if valeur != "":
                total += 1

                if valeur == "-9999" or valeur == "inconnu":
                    nb += 1
        if total > 0:
            pourcentage = ((total - nb) / total) * 100
        else:
            pourcentage = 0
        tableau.append([colonne, total, nb, pourcentage])
    taux = pd.DataFrame(
        tableau,
        columns=["colonne", "total", "valeurs_manquantes", "taux_de_donnees"])
    return taux


taux_donnes(inventaire_ouvrages)









