STYLE_ANCHOR = ", top down view, lush cluster of blooming flowers, intricate detailed petals, dewdrops, soft glowing light, vibrant saturated colors, award winning botanical photography, black background"

PROMPTS = [
    "frosted white snowdrops and blue winter crocus flowers, icy petals, delicate frost crystals" + STYLE_ANCHOR,
    "pale pink cherry blossoms and white anemone flowers, soft spring petals" + STYLE_ANCHOR,
    "red and yellow tulips with golden daffodils, fresh green leaves" + STYLE_ANCHOR,
    "lush wildflower meadow, blue cornflowers, white daisies with yellow centers, purple bellflowers" + STYLE_ANCHOR,
    "tropical pink hibiscus and white orchids, large glossy jungle leaves" + STYLE_ANCHOR,
    "orange marigolds and red dahlias, scattered autumn leaves" + STYLE_ANCHOR,
    "deep purple asters and golden chrysanthemums, fallen red maple leaves" + STYLE_ANCHOR,
    "glowing white lilies with yellow centers, bioluminescent blue petals, magical night garden" + STYLE_ANCHOR,
]

DUREE_SAISON = 15

reseau = op('/project1')
sd = op('/project1/StreamDiffusionTD')

table = op('/project1/saisons') or reseau.create(tableDAT, 'saisons')
table.clear()
for prompt in PROMPTS:
    table.appendRow([prompt])
table.nodeX = sd.nodeX
table.nodeY = sd.nodeY - 300

# absTime plutôt que la timeline : la timeline du projet boucle toutes les 600 frames (~10 s)
sd.par.Promptdict0concept.expr = (
    f"op('/project1/saisons')[int(absTime.seconds // {DUREE_SAISON}) % op('/project1/saisons').numRows, 0].val"
)
sd.par.Promptdict0concept.mode = ParMode.EXPRESSION

print('Saisons :', table.numRows, 'prompts, changement toutes les', DUREE_SAISON, 's')
print('Prompt actuel :', sd.par.Promptdict0concept.eval())
