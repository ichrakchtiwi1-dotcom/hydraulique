[Accueil](#accueil) [Fossé](#fosse) [Erreurs](#erreurs)

# Hydraulique

Calcule la vitesse, le débit et le volume d’eau d’un fossé, et regarde-le en 3D.

[Commencer le calcul](#fosse) [Valeurs fausses : que se passe-t-il ?](#erreurs)

**5 formes de fossé** Rectangulaire, trapézoïdal, triangulaire, circulaire, parabolique.

**Formule de Manning** V, Q, volume d’eau et capacité maximale du fossé.

**Dessin 3D** Le fossé et l’eau, qu’on fait tourner avec la souris ou le doigt.

# Calcul des fossés – formule de Manning

Vitesse V, débit Q et volume d’eau, avec dessin 3D.

**Type de fossé**

Le plus courant (terre, route, irrigation) : talus stables, bon compromis coût et capacité.

Largeur du fond b (m) Fruit des talus m (H/V) Profondeur h (m) Hauteur d’eau y (m) Pente S (m/m) Manning n Longueur L (m)

Vitesse V **0,823** m/s

Débit Q **0,72** m³/s (720,3 L/s)

Volume d’eau (y) **87,5** m³

Capacité max (plein) **250** m³

Section mouillée A **0,875** m²

Périmètre mouillé P **2,803** m

Rayon hydraulique R **0,312** m

Froude **0,44** fluvial

Glisse pour faire tourner, molette ou pincement pour zoomer. La longueur dessinée est schématique : la vraie longueur L sert au volume.

# Valeur fausse : quelle erreur, et que se passe-t-il ?

Clique sur « Tester » pour voir l’erreur directement dans le calculateur.

| Ce que tu saisis | Message affiché | Ce qui se passe |  |
| --- | --- | --- | --- |
| Champ vide, zéro, valeur négative ou lettres (ex. `b = -1`) | Toutes les valeurs doivent être des nombres positifs. | Le calcul s’arrête : les résultats et le dessin restent ceux de la dernière saisie correcte. |  |
| Hauteur d’eau plus grande que la profondeur (ex. `y = 2` pour `h = 1`) | y > h : l’eau déborde, y est limité à h. | Le calcul continue avec y = h : le fossé est plein, c’est son maximum. |  |
| Manning n inhabituel (ex. `n = 0,5`) | n inhabituel (en général 0,010 à 0,080). | Le calcul se fait quand même, mais V et Q ne sont pas réalistes. |  |
| Pente trop forte (ex. `S = 0,5`) | Pente très forte (S > 0,1) : résultat à vérifier. | Le calcul se fait quand même, mais la vitesse devient très grande, à vérifier. |  |
| Virgule décimale (ex. `2,5`) | Aucun message. | La virgule est acceptée, comme 2.5. |  |

[Retour au calcul](#fosse)