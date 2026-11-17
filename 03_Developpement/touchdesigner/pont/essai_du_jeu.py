# Fait jouer le jeu par le chasseur fictif, sans attendre le temps réel, et affiche la chronologie des prises.
# pont/td.sh < pont/essai_du_jeu.py
m = op('/project1/sc_meneur').module
MINUTES = 6
journal = []
vraie_prise = m.attraper


def noter_la_prise(habitant):
    journal.append((m.etat['temps'], m.ESPECES[habitant['espece']]))
    vraie_prise(habitant)


m.attraper = noter_la_prise
m.SON_ACTIF[0] = False
m.habitants.clear(); m.fleurs.clear(); m.ondes.clear()
m.etat.update(etage=m.COMMUN, prises=0, legende_restante=0, rare_restant=0, treve=0, avant_passage=1800, chaleur=0.0, presences=(1.0, 0.0))
m.chasseur.update(x=160.0, y=90.0)
depart = m.etat['temps']
legendes_parties, etage_avant = 0, m.COMMUN
for image in range(MINUTES * 3600):
    m.etat['temps'] += 1
    m.visiteurs[:] = [m.chasseur]
    m.promener_le_chasseur_fictif()
    m.cultiver_le_jardin()
    m.mener_le_jeu()
    for rang, habitant in enumerate(list(m.habitants)):
        m.vivre(habitant, rang)
    if etage_avant == m.LEGENDE and m.etat['etage'] == m.COMMUN and (not journal or journal[-1][1] not in ('baleine', 'phenix') or journal[-1][0] != m.etat['temps']):
        legendes_parties += 1
    etage_avant = m.etat['etage']
m.attraper = vraie_prise
m.SON_ACTIF[0] = True
m.visiteurs.clear()
legendes = [round((quand - depart) / 60) for quand, qui in journal if qui in ('baleine', 'pieuvre')]
rares = [round((quand - depart) / 60) for quand, qui in journal if qui in ('raie', 'tortue', 'meduse', 'requin')]
communs = [round((quand - depart) / 60) for quand, qui in journal if qui in ('poisson', 'papillon')]
print('grands animaux attrapés, dans l ordre :', [qui for _, qui in journal if qui not in ('poisson', 'papillon')])
print('premier commun à', communs[:1], 's | rares attrapés à', rares, 's | légendes attrapées à', legendes, 's | communs attrapés :', len(communs))
