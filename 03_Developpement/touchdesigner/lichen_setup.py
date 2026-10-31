# Change seulement le premier prompt (stade lichen, énergie basse) sans relancer energie_setup.py.
# Les nuages verts flous du stade lichen deviennent des filaments qui rampent, comme le front de pousse.
ANCIEN = "bioluminescent lichen patterns on dark forest floor, soft teal glow"
NOUVEAU = "thin branching bioluminescent lichen filaments creeping across dark forest floor, fine teal threads"
TEXTE = globals().get('TEXTE', NOUVEAU)

par = op('/project1/StreamDiffusionTD').par.Promptdict0concept
avant = par.eval()
debut = ANCIEN if avant.startswith(ANCIEN) else NOUVEAU if avant.startswith(NOUVEAU) else None
if debut is None:
    raise RuntimeError('Prompt du lichen inattendu, rien changé : ' + avant)
par.val = TEXTE + avant[len(debut):]
print('Prompt lichen :', par.eval())
print("Pour revenir à l'ancien : TEXTE = '" + ANCIEN + "' puis relancer ce script")
