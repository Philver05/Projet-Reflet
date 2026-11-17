# Fait jouer le jeu par le chasseur fictif, sans attendre le temps réel, et affiche la chronologie des prises.
# Le jeu en cours est remis à zéro avant et après. Usage : pont/td.sh < pont/essai_du_jeu.py
m = op('/project1/sc_meneur').module
MINUTES = 6
GRANDS = ('raie', 'tortue', 'meduse', 'requin', 'salamandre', 'serpent', 'scarabee')
LEGENDES = ('baleine', 'pieuvre', 'phenix', 'dragon')


def remettre_a_zero():
    m.habitants.clear(); m.fleurs.clear(); m.ondes.clear(); m.journal.clear(); m.visiteurs.clear()
    m.etat['derniers'].clear()
    m.etat.update(etage=m.COMMUN, prises=0, legende_restante=0, rare_restant=0, treve=0, avant_passage=1800)
    m.chasseur.update(x=160.0, y=90.0)


bestiaire_avant = set(m.bestiaire)
m.SON_ACTIF[0] = False
remettre_a_zero()
depart = m.etat['temps']
escorte_max = 0
try:
    for image in range(MINUTES * 3600):
        m.etat['temps'] += 1
        m.visiteurs[:] = [m.chasseur]
        m.promener_le_chasseur_fictif()
        m.cultiver_le_jardin()
        m.mener_le_jeu()
        for rang, habitant in enumerate(list(m.habitants)):
            m.vivre(habitant, rang)
        escorte_max = max(escorte_max, len(m.compagnons_de(m.chasseur)))
    secondes = lambda especes: [round((quand - depart) / 60) for quand, qui in m.journal if qui in especes]
    communs = [round((quand - depart) / 60) for quand, qui in m.journal if qui in ('poisson', 'papillon')]
    print('grands animaux attrapés, dans l ordre :', [qui for _, qui in m.journal if qui not in ('poisson', 'papillon')])
    print('premier commun à', communs[:1], 's | rares attrapés à', secondes(GRANDS), 's | légendes attrapées à', secondes(LEGENDES),
          's | communs attrapés :', len(communs), '| escorte la plus nombreuse :', escorte_max)
finally:
    # L'essai ne doit rien laisser derrière lui : ni prises au bestiaire du jour, ni son coupé
    m.bestiaire.clear(); m.bestiaire.update(bestiaire_avant)
    with open(m.FICHIER_DU_BESTIAIRE, 'w', encoding='utf-8') as fichier:
        m.json.dump({'jour': m.datetime.date.today().isoformat(), 'especes': sorted(bestiaire_avant)}, fichier)
    remettre_a_zero()
    m.SON_ACTIF[0] = True
