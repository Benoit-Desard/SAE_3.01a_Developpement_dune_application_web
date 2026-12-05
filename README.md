# FESTIUT' O

## Présentation

Application web de gestion de festivals permettant aux clients de découvrir des festivals et des artistes, d'acheter des billets et de gérer leurs favoris. Les organisateurs peuvent gérer leurs événements et hébergements, tandis que les administrateurs administrent les données de l'application.

## Équipe

- Benoit Desard
- Esus Crouet
- Evan Février
- Raphaël Le Bihan

## Installation et lancement

Depuis la racine du projet, créez un environnement virtuel et installez les dépendances :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Puis lancez le serveur depuis le dossier `Flask` :

```powershell
cd Flask
flask run
```

L'application est accessible à l'adresse http://127.0.0.1:5000.

## Tests et couverture

Depuis le dossier `Flask`, exécutez les tests avec la couverture :

```powershell
python -m coverage run -m pytest
```

Afficher le rapport dans le terminal :

```powershell
python -m coverage report -m
```

Générer le rapport HTML, disponible dans `Flask/htmlcov/index.html` :

```powershell
python -m coverage html
```
