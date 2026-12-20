# Cockpit Duo

Tableau de bord local pour Microsoft Flight Simulator 2024 sur un deuxième moniteur Windows. Pour la simulation uniquement.

## Démarrer

1. [Télécharger le ZIP](https://github.com/lolinetteu/cockpit-duo/archive/refs/heads/main.zip) et extraire le dossier entier.
2. Pour une démo sans installation, ouvrir **Cockpit.html** dans Edge ou Chrome et choisir Démo C172, Démo DR400 ou Démo DA40 NG.
3. Pour un vol connecté, installer [Python 3.12 64 bits](https://www.python.org/downloads/windows/) avec le lanceur py, puis ouvrir **Demarrer.cmd**. Le premier lancement nécessite Internet pour installer SimConnect 0.4.26 dans un environnement Python local.
4. Laisser la console ouverte et charger un vol. Dans la page ouverte automatiquement, conserver **SimConnect** et **Profil auto**.
5. Avec **Windows + P**, choisir **Étendre**. Déplacer la fenêtre du navigateur avec **Windows + Maj + ← ou →**, puis cliquer sur **Plein écran**. **Échap** rétablit les menus.

Le serveur écoute uniquement sur 127.0.0.1. Si la page ne s’ouvre pas, copier l’adresse de la console dans le navigateur du même PC. Fermer la console pour arrêter le serveur.

## Profils

- **Diamond DA40 NG** — double écran, instruments de secours, compas et éclairage.
- **Cessna 172** — deux écrans simplifiés inspirés du G1000. Le PFD indique le cap magnétique. Le MFD affiche le régime, le carburant total, la vitesse sol et cinq minutes de trace GPS, nord vrai en haut. Sans cartographie ni plan de vol.
- **Robin DR400-100 Cadet** — planche claire inspirée du F-GYKI, vitesse en KT, trim vertical à droite. Les voyants suivent les données simulées. Les huit bascules sont cliquables. Les instruments supplémentaires affichent un tiret si leur donnée est indisponible.

Le champ TITLE de SimConnect commande la sélection. Les C172 et Skyhawk utilisent tous la présentation numérique et les DR400 la présentation analogique. Pour une livrée inconnue, sélectionner le profil manuellement. Revenir à Profil auto pour réactiver la détection.

Les essais utilisent des données simulées. La connexion à FS2024 reste à valider sous Windows.

## Repères du DR400

Plages indicatives choisies pour la simulation, à confirmer pour la variante utilisée. Les valeurs sont réglables dans les cinq appels à `gauge` de Cockpit.html.

| Cadran | Vert | Rouge |
|---|---|---|
| Pression d’huile | 55 à 95 psi | sous 25 ou au-dessus de 115 psi |
| Température d’huile | 60 à 115 °C | au-dessus de 118 °C |
| Essence | 20 à 100 % du réservoir | sous 10 % |
| Bus électrique 14 V | 13 à 14,8 V | sous 11,5 ou au-dessus de 15 V |
| Pression d’essence | 0,5 à 8 psi | hors de cette plage |

La quantité reste affichée en litres. Si la capacité manque, l’échelle utilise 110 L. Les volets reprennent le cran de la commande SimConnect, ou le pourcentage arrondi au cran le plus proche si l’index manque. La démo change de cran toutes les cinq secondes.

### Horizon Garmin et voyants du Robin

Les rubans indiquent la vitesse air en KT et l’altitude en pieds. GS affiche la vitesse sol en KT et le QNH est en hPa. TRK reprend la route magnétique GPS et affiche des tirets sous 1 kt ou en l’absence de donnée.

- HUILE s’allume sous 25 psi ou au-dessus de 118 °C. ESS indique un niveau inférieur à 10 % de la capacité totale. Ces seuils sont indicatifs.
- ALT signale un alternateur inactif. Si cet état manque, le voyant utilise une tension inférieure à 11,5 V.
- POMPE indique une pompe active ou commandée. VOLETS suit le cran affiché. Il reste éteint à 0 et s’allume aux crans 1 et 2.
- ATTERRIS suit le phare d’atterrissage.

Ces voyants sont une interprétation des variables standard SimConnect. Une information absente sans valeur de repli laisse le voyant éteint.

### Commandes du Robin

Cliquer sur une bascule pour inverser son état. En démo, les changements restent locaux. En mode SimConnect, les clics commandent l’avion chargé dans FS2024, même si le profil Robin a été sélectionné manuellement.

- ANTI-COL commande le feu de balise, NAV les feux de position, ATTERRIS le phare d’atterrissage et ROULAGE le feu de roulage.
- BAT et ALT commandent la batterie principale et l’alternateur 1. POMPE commande la pompe électrique du moteur 1.
- RADIO actionne le général avionique, qui peut alimenter plusieurs appareils selon l’avion.

Le trait vert marque une commande sur 1. Le trait orange indique une attente de confirmation. Un point d’interrogation signifie que la position est indisponible et le clic est désactivé. Les autres boutons sont décoratifs.

### Chronomètre du Robin

Les clics successifs sur SET démarrent, arrêtent puis remettent à zéro le chronomètre. Le voyant vert indique la marche, le voyant orange l’arrêt. Le temps affiché en heures, minutes et secondes suit le temps réel du navigateur, y compris pendant une pause de FS2024. Un rechargement de la page réinitialise le chrono.

### Cessna 172 · écran principal

Le PFD présente les fréquences NAV et COM actives et en attente, les paramètres moteur, les rubans de vitesse et d’altitude et la rose de cap. Le calage est en inHg, la vitesse en KT et le carburant de la colonne moteur en gallons US. Le second écran conserve les litres. Les plages de vitesse sont indicatives pour un C172S.

Les indications GPS dépendent des variables standard que FS2024 expose pour le vol actif. Le CDI est simplifié avec une pleine déviation à 1 NM. Les touches inférieures sont décoratives. Le fond représente l’attitude sans relief réel. Les données de démonstration sont fictives.

### Diamond DA40 NG

La détection reconnaît DA40 NG et DA-40 NG dans le titre. Pour les autres titres, choisir le profil à la main. Cliquer sur l’écran droit pour alterner entre la page de démarrage et la trace GPS des cinq dernières minutes.

Les bascules LANDING, TAXI, POSITION et STROBE commandent les feux du simulateur en mode connecté. Les autres touches et les commandes moteur sont décoratives. POWER LEVER indique la position de la manette en pourcentage. PROP RPM indique le régime de l’hélice. Les données optionnelles absentes sont signalées par un tiret ou un point d’interrogation. Les arcs de vitesse sont indicatifs pour la simulation.
