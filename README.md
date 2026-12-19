# Cockpit Duo

Tableau de bord local pour Microsoft Flight Simulator 2024 sur un deuxième moniteur Windows. Pour la simulation uniquement.

## Démarrer

1. [Télécharger le ZIP](https://github.com/lolinetteu/cockpit-duo/archive/refs/heads/main.zip) et extraire le dossier entier.
2. Pour une démo sans installation, ouvrir **Cockpit.html** dans Edge ou Chrome et choisir Démo C172 ou Démo DR400.
3. Pour un vol connecté, installer [Python 3.12 64 bits](https://www.python.org/downloads/windows/) avec le lanceur py, puis ouvrir **Demarrer.cmd**. Le premier lancement nécessite Internet pour installer SimConnect 0.4.26 dans un environnement Python local.
4. Laisser la console ouverte et charger un vol. Dans la page ouverte automatiquement, conserver **SimConnect** et **Profil auto**.
5. Avec **Windows + P**, choisir **Étendre**. Déplacer la fenêtre du navigateur avec **Windows + Maj + ← ou →**, puis cliquer sur **Plein écran**. **Échap** rétablit les menus.

Le serveur écoute uniquement sur 127.0.0.1. Si la page ne s’ouvre pas, copier l’adresse de la console dans le navigateur du même PC. Fermer la console pour arrêter le serveur.

## Profils

- **Cessna 172** — deux écrans simplifiés inspirés du G1000. Le PFD indique le cap magnétique. Le MFD affiche le régime, le carburant total, la vitesse sol et cinq minutes de trace GPS, nord vrai en haut. Sans cartographie ni plan de vol.
- **Robin DR400-100 Cadet** — planche claire inspirée du F-GYKI, vitesse en km/h, trim vertical à droite. Les voyants suivent les données simulées. Les interrupteurs sont décoratifs. Les instruments supplémentaires affichent un tiret si leur donnée est indisponible.

Le champ TITLE de SimConnect commande la sélection. Les C172 et Skyhawk utilisent tous la présentation numérique et les DR400 la présentation analogique. Pour une livrée inconnue, sélectionner le profil manuellement. Revenir à Profil auto pour réactiver la détection.

Lecture seule. Les essais utilisent des données simulées. La connexion à FS2024 reste à valider sous Windows.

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

Les rubans indiquent la vitesse air en km/h et l’altitude en pieds. GS affiche la vitesse sol en km/h et le QNH est en hPa. TRK reprend la route magnétique GPS et affiche des tirets sous 1 kt ou en l’absence de donnée.

- HUILE s’allume sous 25 psi ou au-dessus de 118 °C. ESS indique un niveau inférieur à 10 % de la capacité totale. Ces seuils sont indicatifs.
- ALT signale un alternateur inactif. Si cet état manque, le voyant utilise une tension inférieure à 11,5 V.
- POMPE indique le fonctionnement de la pompe à carburant moteur 1, avec repli sur sa commande. VOLETS indique la sortie physique du volet gauche, avec repli sur la commande.
- PITOT et PHARE suivent le réchauffage Pitot et le phare d’atterrissage.

Ces voyants sont une interprétation des variables standard SimConnect. Une information absente sans valeur de repli laisse le voyant éteint.
