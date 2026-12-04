#Marlyse

def figure_hauteur_de_chute (inventaire : gpd.GeoDataFrame) -> plt.figure :
    """Permet de créer une figure de la hauteur de chute selon l'usage

    Parameters :
        inventaire : gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage, id, sources, type, état, usage, hauteur de chute

    Returns :
        figure : plt.figure
            Figure reprÃ©sentant la rÃ©partition des hauteurs de chute (en mètres) en fonction de l'usage des ouvrages
    """
    pass


def comparaison_source(inventaire : gpd.GeoDataFrame) -> pd.DataFrame :
    """Permet de savoir le nombre d'ouvrage dans BD TOPO, ROE, les deux ou dont les infos sont diffÃ©rentes selon la source.

    Parameters :
        inventaire : gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage, id, sources, type, état, usage, hauteur de chute

    Returns :
        comparaison : pd.DataFrame
            Tableau comptant les ouvrages prÃ©sents dans ROE, BD TOPO, les deux, ou dont les infos sont différentes

   """
   pass

def taux_donnees(inventaire: gpd.GeoDataFrame) -> pd.DataFrame :
    """Â¨Permet de créer un tableau contenant le % d'ouvrages possÃ©dant une donnÃ©e pour chaque type d'information (type, état, usage, hauteur de chute...)

    Parameters :
        inventaire : gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage, id, sources, type, Ã©tat, usage, hauteur de chute

    Returns :
        taux : pd.DataFrame
            Tableau contenant pour chaque type d'information, le nombre et le % d'ouvrages possÃ©dant une donnée
    """
    pass

def taux_donnees():
    nb_ouvrages=len(inventaire)