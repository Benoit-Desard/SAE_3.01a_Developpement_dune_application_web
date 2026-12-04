# SAE_3.01a_Developpement_dune_application_web

## Lancement de l'application

1. Se mettre dans le répertoire `Flask`.
2. Il faut d'abord créer un environnement virtuel avec :
   ```bash
   virtualenv -p python3 venv
   ```
3. il faut ensuite l'activer :
   ```bash
   source venv/bin/activate
   ```
4. Et maintenant il faut installer les dependances :
   ```bash
   pip install -r requirements.txt
   ```
5. Pour exécuter le programme :
   ```bash
   flask run
   ```
6. Pour lancer les tests :
   ```bash
   coverage run -m pytest
   ```
7. Pour le rapport de couverture :
   ```bash
   coverage report -m
   ```
8. Pour quitter l'environnement virtuel :
   ```bash
   deactivate
   ```

## Groupe H :
Esus Crouet  
Raphaël LeBihan  
Benoît Desard  
Evan Fevrier  

## Initialisation du projet

Créer l'environnement virtuel

```bash
virtualenv -p python3 venv
```
ou
```bash
python3 -m venv venv
```

Activer l'environnement virtuel

```bash
source venv/bin/activate
```

Installer les dépendances nécessaires

```bash
pip install -r requirements.txt
```

## Lancement du projet

Lancer le serveur Flask

```bash
cd Flask && flask run
```

Le projet est ensuite accessible à l'adresse suivante : [http://127.0.0.1:5000/](http://127.0.0.1:5000/)

## Sources des pages de certains éléments CSS utilisés dans le projet

https://freefrontend.com/code/2026-09-16-glowing-neon-glassmorphism-buttons-in-css/
