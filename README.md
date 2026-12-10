# Hydraulique : calcul des fossés (Manning 3D)

Calcul de la **vitesse V**, du **débit Q** et du **volume d'eau** d'un fossé avec la formule de Manning, avec dessin 3D.

Formes disponibles : rectangulaire, trapézoïdale, triangulaire, circulaire, parabolique.

## Contenu

| Fichier | Rôle |
|---|---|
| `index.html` | Le site web (HTML + CSS + JavaScript, 3D avec three.js). Pages : Accueil, Fossé, Erreurs |
| `python/fosse_3d.py` | L'application de bureau Python (Tkinter + matplotlib). Mêmes 3 onglets |
| `python/requirements.txt` | Bibliothèques Python à installer |

## Formules

```
A = section mouillée      P = périmètre mouillé      R = A / P
V = (1/n) · R^(2/3) · √S  (Manning)
Q = V · A
Volume d'eau = A · L      Capacité max = A(plein) · L
```

## Lancer le site

Ouvrir `index.html` dans un navigateur (connexion internet nécessaire pour three.js).

### Le publier avec GitHub Pages
1. Sur GitHub : **Settings > Pages**
2. Source : **Deploy from a branch**, branche `main`, dossier `/ (root)`
3. Le site sera disponible à `https://<ton-nom>.github.io/<nom-du-repo>/`

## Lancer l'application Python

```bash
cd python
pip install -r requirements.txt
python fosse_3d.py
```

Dans le dessin 3D : clic gauche = rotation, clic droit = zoom.

## Erreurs de saisie gérées

| Saisie | Résultat |
|---|---|
| Champ vide, 0, négatif, lettres | Message d'erreur, calcul bloqué |
| `y > h` | `y` limité à `h` (fossé plein) |
| `n` hors 0,010 à 0,200 | Avertissement |
| `S > 0,1` | Avertissement |
