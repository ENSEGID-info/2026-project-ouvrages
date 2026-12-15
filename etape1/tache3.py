import time
from pathlib import Path

import geopandas as gpd
import requests

def tableau_ouvrages_usage(
    inventaire: gpd.GeoDataFrame,
    chemin_sortie_csv: str,
    chemin_sortie_shp: str = "shapefiles_avec_vallee/test.shp",
    chemin_bassin: str = "shapefiles/bassins_versants.shp",
    col_usage: str = "usage",
    col_vallee: str = "vallee",
) -> str:
    """Crée un tableau du nombre et du % d'ouvrages par usage et par vallée,
    l'enregistre en CSV, et crée un shapefile des ouvrages situés dans les
    vallées étudiées avec le nom de leur vallée.

    Les ouvrages qui n'appartiennent à aucune vallée sont exclus du shapefile
    et du tableau.

    Parameters :
        inventaire : gpd.GeoDataFrame
            Tableau contenant pour chaque ouvrage : id, sources, type, état,
            usage, hauteur de chute (avec une géométrie).
        chemin_sortie_csv : str
            Chemin du fichier CSV de sortie.
        chemin_sortie_shp : str
            Chemin du shapefile de sortie (ouvrages + colonne de la vallée).
        chemin_bassin : str
            Chemin du shapefile des bassins versants.
        col_usage : str
            Nom de la colonne d'usage dans l'inventaire.
        col_vallee : str
            Nom de la colonne de la vallée dans le shapefile des bassins
            versants. Elle porte le même nom dans le shapefile de sortie.

    Returns :
        chemin_csv : str
            Chemin du fichier CSV contenant le nombre et le % d'ouvrages
            par usage et par vallée.
    """
    bassins = gpd.read_file(chemin_bassin)
    if bassins.crs is None:
        bassins = bassins.set_crs("EPSG:2154")
    inventaire = inventaire.reset_index(drop=True)
    if inventaire.crs is None:
        inventaire = inventaire.set_crs("EPSG:2154")

    if col_vallee not in bassins.columns:
        raise KeyError(
            f"Colonne '{col_vallee}' absente de {Path(chemin_bassin).name}. "
            f"Colonnes disponibles : {list(bassins.columns)}"
        )
    if col_usage not in inventaire.columns:
        raise KeyError(
            f"Colonne '{col_usage}' absente de l'inventaire. "
            f"Colonnes disponibles : {list(inventaire.columns)}"
        )
    if col_vallee in inventaire.columns:
        print(f"/!\\ La colonne '{col_vallee}' existe déjà dans l'inventaire : elle sera remplacée.")

    # Chaque ouvrage est représenté par son centroïde (calculé en projection)
    pts = inventaire[["geometry"]].to_crs(bassins.crs)
    pts["geometry"] = pts.geometry.centroid

    # Jointure spatiale : dans quelle vallée se trouve chaque ouvrage ?
    bv = bassins[[col_vallee, "geometry"]].rename(columns={col_vallee: "_vallee_bv"})
    jointure = gpd.sjoin(pts, bv, how="left", predicate="within")
    # Un ouvrage à cheval sur deux bassins ne doit être compté qu'une fois
    jointure = jointure[~jointure.index.duplicated(keep="first")]

    # Inventaire d'origine (géométrie et CRS inchangés) + nom de la vallée
    resultat = inventaire.copy()
    resultat[col_vallee] = jointure["_vallee_bv"]

    # On ne garde que les ouvrages situés dans une vallée étudiée
    dans_vallee = resultat[resultat[col_vallee].notna()].copy()
    n_exclus = len(resultat) - len(dans_vallee)
    print(f"{len(dans_vallee)} ouvrages dans les vallées étudiées, {n_exclus} exclus (hors vallées).")

    # Nouveau shapefile
    chemin_shp = Path(chemin_sortie_shp)
    chemin_shp.parent.mkdir(parents=True, exist_ok=True)
    dans_vallee.to_file(chemin_shp)
    print(f"Shapefile enregistré : {chemin_shp}")

    # Tableau : nombre d'ouvrages par vallée et par usage
    base = dans_vallee[[col_vallee, col_usage]].copy()
    base[col_usage] = base[col_usage].fillna("Non renseigné")
    tableau = (
        base.groupby([col_vallee, col_usage])
        .size()
        .rename("nombre")
        .reset_index()
    )
    # % d'ouvrages par usage au sein de chaque vallée (total vallée = 100 %)
    total_vallee = tableau.groupby(col_vallee)["nombre"].transform("sum")
    tableau["pourcentage"] = (100 * tableau["nombre"] / total_vallee).round(1)

    chemin_csv = Path(chemin_sortie_csv)
    chemin_csv.parent.mkdir(parents=True, exist_ok=True)
    # sep=";" et utf-8-sig pour une ouverture correcte dans Excel en français
    tableau.to_csv(chemin_csv, index=False, sep=";", encoding="utf-8-sig")

    return str(chemin_csv)


if __name__ == "__main__":
    inventaire = gpd.read_file("shapefiles/test.shp")
    print(tableau_ouvrages_usage(inventaire, "resultats/ouvrages_par_usage_vallee.csv"))

def extrait_mnt_lidar(
    fichier_entree="shapefiles_avec_vallee/test.shp",
    col_id="id",                              # à adapter au nom de ta colonne d'identifiants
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
    
    
    


    
    
    pass