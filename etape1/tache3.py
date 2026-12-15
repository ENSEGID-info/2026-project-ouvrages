#EVAN

import shapely.geometry

import time
from pathlib import Path

import geopandas as gpd
import requests


def extrait_mnt_lidar(
    fichier_entree="shapefiles/inventaire_ouvrages.shp",
    col_id="ID",                              # à adapter au nom de ta colonne d'identifiants
    dossier_sortie="liste MNT lidar",
    fichier_sortie="shapefiles_avec_mnt/inventaire_ouvrages.shp",
    col_chemin="chemin_mnt",                  # 10 caractères max pour un shapefile
    chemin_absolu=True,
    cote_m=200,
    res_m=0.5,
    layer="IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93",
    pause_s=0.5,
    nb_essais=3,
):
    url = "https://data.geopf.fr/wms-r/wms"

    fichier_entree = Path(fichier_entree)
    if not fichier_entree.exists():
        raise FileNotFoundError(f"Fichier introuvable : '{fichier_entree.resolve()}'")

    dossier = Path(dossier_sortie)
    dossier.mkdir(parents=True, exist_ok=True)
    fichier_sortie = Path(fichier_sortie)
    fichier_sortie.parent.mkdir(parents=True, exist_ok=True)

    # Lecture du shapefile
    g = gpd.read_file(fichier_entree)
    if g.crs is None:
        g = g.set_crs("EPSG:2154")

    if col_id not in g.columns:
        raise KeyError(
            f"Colonne '{col_id}' absente de {fichier_entree.name}. "
            f"Colonnes disponibles : {list(g.columns)}"
        )

    # Centroïdes calculés en Lambert 93 (la géométrie d'origine n'est pas modifiée)
    centres = g.to_crs("EPSG:2154").geometry.centroid

    g[col_chemin] = None
    demi = cote_m / 2
    n_px = int(cote_m / res_m)
    nb = len(g)
    erreurs = []
    nb_ok = 0
    vus = set()

    for i, (idx, row) in enumerate(g.iterrows(), start=1):
        if row.geometry is None or row.geometry.is_empty:
            print(f"[{i}/{nb}] géométrie vide, ignoré")
            continue

        ident = str(row[col_id])
        if ident in vus:
            print(f"  /!\\ identifiant en double : {ident} (le fichier sera écrasé)")
        vus.add(ident)

        chemin = dossier / f"mnt_{ident}.tif"
        chemin_txt = str(chemin.resolve() if chemin_absolu else chemin)

        if chemin.exists():
            print(f"[{i}/{nb}] {chemin.name} déjà présent, ignoré")
            g.at[idx, col_chemin] = chemin_txt
            nb_ok += 1
            continue

        x, y = float(centres.loc[idx].x), float(centres.loc[idx].y)
        params = {
            "SERVICE": "WMS",
            "VERSION": "1.3.0",
            "REQUEST": "GetMap",
            "LAYERS": layer,
            "STYLES": "",
            "FORMAT": "image/geotiff",
            "CRS": "EPSG:2154",
            "BBOX": f"{x - demi},{y - demi},{x + demi},{y + demi}",
            "WIDTH": n_px,
            "HEIGHT": n_px,
        }

        for essai in range(1, nb_essais + 1):
            try:
                r = requests.get(url, params=params, timeout=120)
                r.raise_for_status()
                if "tiff" not in r.headers.get("Content-Type", "").lower():
                    raise RuntimeError(f"Réponse inattendue du serveur : {r.text[:300]}")
                chemin.write_bytes(r.content)
                g.at[idx, col_chemin] = chemin_txt
                nb_ok += 1
                print(f"[{i}/{nb}] {chemin.name} OK")
                break
            except Exception as e:
                print(f"[{i}/{nb}] {chemin.name} essai {essai} échoué : {e}")
                if essai == nb_essais:
                    erreurs.append(ident)
                else:
                    time.sleep(2)
        time.sleep(pause_s)

    g.to_file(fichier_sortie)
    print(f"\nShapefile enregistré : {fichier_sortie}")
    print(f"Terminé. {nb_ok} fichiers OK, {len(erreurs)} échecs.")
    if erreurs:
        print("Ouvrages en échec :", erreurs)
    return erreurs


if __name__ == "__main__":
    extrait_mnt_lidar()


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
    tableau=gpd.to_file('inventaire.csv')

    
    
    pass