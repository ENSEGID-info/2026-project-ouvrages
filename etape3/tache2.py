# Barry_Abdoul

#Entrée : BD TOPO
#La fonction extrait la surface d'eau en amont de l'ouvrage et la surface d'eau du bassin versant total
#Sortie : surface d'eau en amont de l'ouvrage et la surface d'eau du bassin versant total 
pass 

#Entrée : volume_vallée(volume_stocké : float)
# La fonction somme le volume d'eau stocké derrière chaque ouvrage
# via la somme sur l'ensemble des ouvrages du cours d'eau    
# Sortie : sum : float
pass

# Entrée : part_bassin (surface_eau_ouvrage : float, surface_eau_bassin : float)
# La fonction calcule la part de chaque ouvrage dans le bassin versant total.    
# Sortie : (surface_eau_ouvrage/surface_eau_bassin)*100 : float
pass

def volume_vallée(volumes):
    return sum(volumes)
               
def part_basssin(surface_ouvrage,surface_bassin):
    return (surface_ouvrage / surface_bassin)*100