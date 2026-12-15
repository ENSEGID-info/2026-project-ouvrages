"""

Principe : on découpe chaque cours d'eau en fenêtres de `pas` mètres. Dans chaque
fenêtre, on mesure la surface en eau (BD TOPO, SURFACE_HYDROGRAPHIQUE) située à
moins de `rayon` mètres de l'axe, puis largeur = aire / longueur de la fenêtre.

Limites à mentionner dans le rapport :
- la BD TOPO ne cartographie en surface que les cours d'eau assez larges
  (environ > 7,5 m) : sur les petits tronçons la largeur est NaN, on la complète
  par interpolation le long du cours d'eau (colonne `source`) ;
- c'est une largeur en eau à la date de la prise de vue, pas la largeur du lit
  plein bord : elle la sous-estime, surtout pour les rivières à bancs de graviers.
"""
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.ops import substring

CRS = "EPSG:2154"


# ---------------------------------------------------------------- chargement
def charger_surfaces_eau(shp_surface_eau, bassins, natures_exclues=()):
    """Lit SURFACE_HYDROGRAPHIQUE.shp de la BD TOPO, découpée sur les bassins."""
    bassins = bassins.to_crs(CRS)
    eau = gpd.read_file(shp_surface_eau, bbox=tuple(bassins.total_bounds)).to_crs(CRS)
    eau = gpd.clip(eau, bassins)
    if "NATURE" in eau.columns:
        print("Valeurs de NATURE :", eau["NATURE"].value_counts().to_dict())
        eau = eau[~eau["NATURE"].isin(natures_exclues)]
    return eau[["geometry"]].explode(index_parts=False).reset_index(drop=True)


# ------------------------------------------------------------------- mesure
def orienter_depuis_exutoire(ligne, exutoire):
    """Retourne la ligne pour qu'elle démarre à l'exutoire (distance = 0 à l'aval)."""
    if ligne.boundary.geoms[-1].distance(exutoire) < ligne.boundary.geoms[0].distance(exutoire):
        return type(ligne)(list(ligne.coords)[::-1])
    return ligne


def largeur_le_long(ligne, eau, pas=50.0, rayon=60.0):
    """Largeur en eau tous les `pas` m le long d'une ligne orientée aval -> amont."""
    L = ligne.length
    sindex = eau.sindex
    lignes = []
    for d in np.arange(pas / 2, L, pas):
        d0, d1 = max(0, d - pas / 2), min(L, d + pas / 2)
        seg = substring(ligne, d0, d1)
        if seg.length < 1:
            continue
        zone = seg.buffer(rayon, cap_style="flat")
        idx = list(sindex.query(zone, predicate="intersects"))
        aire = eau.geometry.iloc[idx].intersection(zone).area.sum() if idx else 0.0
        lignes.append({"distance_m": 0.5 * (d0 + d1), "largeur_m": aire / seg.length})
    df = pd.DataFrame(lignes)
    # 0 = pas de surface en eau cartographiée (cours d'eau trop étroit) -> NaN
    df.loc[df["largeur_m"] < 1.0, "largeur_m"] = np.nan
    return df


def completer_largeurs(df, largeur_defaut=None):
    """Comble les NaN par interpolation le long du profil (puis valeur par défaut)."""
    df = df.copy()
    df["source"] = np.where(df["largeur_m"].notna(), "BDTOPO", "interpolee")
    df["largeur_m"] = df["largeur_m"].interpolate(limit_direction="both")
    if df["largeur_m"].isna().any():  # aucune surface en eau sur tout le cours d'eau
        v = largeur_defaut if largeur_defaut is not None else 5.0
        df["largeur_m"] = df["largeur_m"].fillna(v)
        df["source"] = "valeur_par_defaut"
    return df


def largeurs_cours_eau(cours_eau, eau, exutoires=None, pas=50.0, rayon=60.0):
    """
    cours_eau : GeoDataFrame, colonne 'nom' + geometry (LineString), Lambert 93
    exutoires : dict {nom: Point} pour orienter les lignes (optionnel)
    Renvoie un DataFrame : nom, distance_m, largeur_m, source
    """
    sorties = []
    for _, r in cours_eau.to_crs(CRS).iterrows():
        ligne = r.geometry
        if ligne.geom_type == "MultiLineString":
            from shapely.ops import linemerge
            ligne = linemerge(ligne)
        if exutoires is not None:
            ligne = orienter_depuis_exutoire(ligne, exutoires[r["nom"]])
        df = completer_largeurs(largeur_le_long(ligne, eau, pas, rayon))
        df.insert(0, "nom", r["nom"])
        sorties.append(df)
    return pd.concat(sorties, ignore_index=True)


# ------------------------------------------------------ utilisation en aval
def largeur_a_distance(table, nom, distances):
    """Largeur interpolée aux distances voulues (ex. profil du SG2)."""
    t = table[table["nom"] == nom].sort_values("distance_m")
    return np.interp(distances, t["distance_m"], t["largeur_m"])


def volume_stocke(distances, z_actuel, z_reconstruit, largeurs):
    """Volume (m3) = intégrale de (écart d'altitude x largeur) le long du profil."""
    ecart = np.clip(np.asarray(z_actuel) - np.asarray(z_reconstruit), 0, None)
    return np.trapezoid(ecart * np.asarray(largeurs), distances)


# ------------------------------------------------------------------ exemple
if __name__ == "__main__":
    bassins = gpd.read_file("bassins_versants.shp")
    eau = charger_surfaces_eau(
        "BDTOPO/.../HYDROGRAPHIE/SURFACE_HYDROGRAPHIQUE.shp", bassins
    )
    # cours d'eau principaux issus du SG2 (une ligne par cours d'eau)
    cours = gpd.read_file("cours_eau_principaux.shp")  # colonnes : nom, geometry
    exu = gpd.read_file("exutoires_recales.shp")
    # adapter la clé au champ de `exu` qui identifie chaque bassin
    exutoires = {"Gave d'Ossau": exu.geometry.iloc[0], "Saison": exu.geometry.iloc[1]}

    tab = largeurs_cours_eau(cours, eau, exutoires, pas=50, rayon=60)
    tab.to_csv("largeurs_lit.csv", index=False)
    print(tab.groupby("nom")["largeur_m"].describe())