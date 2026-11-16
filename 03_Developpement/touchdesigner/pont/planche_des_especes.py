# Pose un animal de chaque grande espèce d'un monde sur le sol, immobile, pour vérifier les dessins.
# MONDE_A_MONTRER = 0 (eau) ou 1 (lave), puis : pont/td.sh < pont/planche_des_especes.py
m = op('/project1/sc_meneur').module
monde = globals().get('MONDE_A_MONTRER', 0)
m.habitants.clear()
m.etat['chaleur'] = float(monde)
modeles = [modele for etage in (m.RARE, m.LEGENDE) for modele in m.MONDES[monde]['etages'][etage]]
for rang, modele in enumerate(modeles):
    m.etat['derniers'][(monde, m.RARE)] = [modele]
    habitant = m.faire_entrer(monde, m.RARE)
    habitant.update(x=45 + 78 * (rang % 4), y=48 + 84 * (rang // 4), cap=0.3, vie=1.0, entree=0, allure=0.0, fuite=0.0, taille=modele['taille'] * 0.62)
    habitant['caps'] = [0.3] * m.MEMOIRE
m.etat['derniers'].clear()
m.etat.update(etage=m.LEGENDE, legende_restante=600, treve=600)
print([m.ESPECES[h['espece']] for h in m.habitants])
