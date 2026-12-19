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
- **Robin DR400-100 Cadet** — planche claire inspirée du F-GYKI, vitesse en km/h, trim vertical à droite. Les voyants supérieurs et les interrupteurs sont décoratifs. Les instruments supplémentaires affichent un tiret si leur donnée est indisponible.

Le champ TITLE de SimConnect commande la sélection. Les C172 et Skyhawk utilisent tous la présentation numérique et les DR400 la présentation analogique. Pour une livrée inconnue, sélectionner le profil manuellement. Revenir à Profil auto pour réactiver la détection.

Lecture seule. Les essais utilisent des données simulées. La connexion à FS2024 reste à valider sous Windows.
