// La vidéo de l'installation au mur, montrée dans la page. Sans ce script, le lien ouvre simplement la vidéo.
(() => {
    const fenetre = document.getElementById('mur');
    if (!fenetre || !fenetre.showModal) return;
    const video = fenetre.querySelector('video');
    const son = () => window.reflet && window.reflet.son;
    for (const lien of document.querySelectorAll('.voir-le-mur')) {
        lien.addEventListener('click', (e) => {
            e.preventDefault();
            fenetre.showModal();
            // L'aquarium se tait pendant la vidéo
            if (son()) son().suspendre(true);
            video.play().catch(() => {});
        });
    }
    fenetre.addEventListener('close', () => {
        video.pause();
        if (son()) son().suspendre(document.hidden);
    });
    // Un clic à côté de la vidéo referme
    fenetre.addEventListener('click', (e) => { if (e.target === fenetre) fenetre.close(); });
})();
