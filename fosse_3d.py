"""
Hydraulique : calcul des fossés / canaux (formule de Manning) avec dessin 3D.
Trois onglets : Accueil, Fossé (calcul + 3D), Erreurs (valeurs fausses).
Types : Rectangulaire, Trapézoïdal, Triangulaire, Circulaire, Parabolique.

Installation (une seule fois) :  pip install matplotlib numpy
Lancement :                      python fosse_3d.py
Dans le dessin 3D : clic gauche + souris = rotation, clic droit = zoom.
"""
import tkinter as tk
from tkinter import ttk
from math import sqrt, acos, sin, pi, asinh

import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ----------------------------------------------------------------------
#  Définition des types de fossés : paramètres + conseil de choix
# ----------------------------------------------------------------------
TYPES = {
    "Rectangulaire": {
        "params": [("b", "Largeur du fond b (m)", "1.0"),
                   ("h", "Profondeur totale h (m)", "1.0")],
        "info": "Parois verticales (béton, maçonnerie). Pour les zones "
                "urbaines où la place est limitée. Bonne capacité, mais "
                "demande des murs solides.",
    },
    "Trapézoïdal": {
        "params": [("b", "Largeur du fond b (m)", "1.0"),
                   ("m", "Fruit des talus m (H/V)", "1.5"),
                   ("h", "Profondeur totale h (m)", "1.0")],
        "info": "Le plus utilisé (terre, route, irrigation). Les talus "
                "inclinés restent stables dans le sol. Bon compromis "
                "coût / capacité.",
    },
    "Triangulaire": {
        "params": [("m", "Fruit des talus m (H/V)", "2.0"),
                   ("h", "Profondeur totale h (m)", "0.6")],
        "info": "Cunette de bord de route, petits débits. Très simple à "
                "réaliser, mais capacité limitée.",
    },
    "Circulaire": {
        "params": [("D", "Diamètre D (m)", "1.0")],
        "info": "Buse ou collecteur (assainissement). Protégé et "
                "compact ; le calcul se fait en écoulement à surface "
                "libre (remplissage partiel y < D).",
    },
    "Parabolique": {
        "params": [("T", "Largeur en surface T (m)", "2.0"),
                   ("h", "Profondeur totale h (m)", "0.8")],
        "info": "Forme naturelle d'un fossé creusé à la pelle ou érodé "
                "par l'eau. Bonne efficacité hydraulique pour un "
                "fossé en terre.",
    },
}

COMMUNS = [
    ("y", "Hauteur d'eau y (m)", "0.5"),
    ("S", "Pente S (m/m)", "0.002"),
    ("n", "Manning n", "0.025"),
    ("L", "Longueur L (m)", "100"),
]


# ----------------------------------------------------------------------
#  Géométrie
# ----------------------------------------------------------------------
def hauteur(t, p):
    return p["D"] if t == "Circulaire" else p["h"]


def demi_largeur(t, p, w):
    """Demi-largeur de la section à la hauteur w au-dessus du fond."""
    if t == "Rectangulaire":
        return p["b"] / 2
    if t == "Trapézoïdal":
        return p["b"] / 2 + p["m"] * w
    if t == "Triangulaire":
        return p["m"] * w
    if t == "Circulaire":
        R = p["D"] / 2
        return sqrt(max(0.0, R * R - (w - R) ** 2))
    if t == "Parabolique":
        return p["T"] / 2 * sqrt(w / p["h"])


def section(t, p, y):
    """Retourne (A, P, T) : section mouillée, périmètre mouillé, largeur
    au miroir pour une hauteur d'eau y."""
    if t == "Rectangulaire":
        b = p["b"]
        return b * y, b + 2 * y, b
    if t == "Trapézoïdal":
        b, m = p["b"], p["m"]
        return (b + m * y) * y, b + 2 * y * sqrt(1 + m * m), b + 2 * m * y
    if t == "Triangulaire":
        m = p["m"]
        return m * y * y, 2 * y * sqrt(1 + m * m), 2 * m * y
    if t == "Circulaire":
        D = p["D"]
        c = min(1.0, max(-1.0, 1 - 2 * y / D))
        th = 2 * acos(c)
        return D * D / 8 * (th - sin(th)), D * th / 2, 2 * demi_largeur(t, p, y)
    if t == "Parabolique":
        Ty = p["T"] * sqrt(y / p["h"])
        A = 2 / 3 * Ty * y
        x = 4 * y / Ty
        P = Ty / 2 * (sqrt(1 + x * x) + asinh(x) / x)
        return A, P, Ty


def calcul(t, p, y, S, n, L):
    A, P, T = section(t, p, y)
    R = A / P
    V = (1 / n) * R ** (2 / 3) * sqrt(S)          # Manning
    Q = V * A
    A_plein = section(t, p, hauteur(t, p))[0]
    return {
        "A": A, "P": P, "T": T, "R": R, "V": V, "Q": Q,
        "vol_eau": A * L, "vol_max": A_plein * L,
        "Fr": V / sqrt(9.81 * A / T) if T > 0 else float("nan"),
    }


# ----------------------------------------------------------------------
#  Dessin 3D
# ----------------------------------------------------------------------
def profil(t, p, hmax):
    """Points (u, w) du contour de la section de w=hmax (gauche) au fond
    puis jusqu'à w=hmax (droite)."""
    ws = np.linspace(0, hmax, 45)
    gauche = [(-demi_largeur(t, p, w), w) for w in ws[::-1]]
    droite = [(demi_largeur(t, p, w), w) for w in ws]
    return gauche + droite


def bande(pts, x0, x1):
    quads = []
    for (u1, w1), (u2, w2) in zip(pts[:-1], pts[1:]):
        quads.append([(x0, u1, w1), (x1, u1, w1), (x1, u2, w2), (x0, u2, w2)])
    return quads


def dessiner(ax, t, p, y):
    ax.clear()
    h = hauteur(t, p)
    y = min(y, h)
    W = 2 * max(demi_largeur(t, p, w) for w in np.linspace(0, h, 30))
    Ld = max(1.2 * W, 2.2 * h)              # longueur d'affichage (schéma)

    # parois du fossé
    pr = profil(t, p, h)
    ax.add_collection3d(Poly3DCollection(
        bande(pr, 0, Ld), facecolor="#b08a5a", edgecolor="none", alpha=0.35))

    # eau
    if y > 1e-9:
        pe = profil(t, p, y)
        ax.add_collection3d(Poly3DCollection(
            bande(pe, 0, Ld), facecolor="#2f80ed", edgecolor="none",
            alpha=0.55))
        hw = demi_largeur(t, p, y)
        ax.add_collection3d(Poly3DCollection(
            [[(0, -hw, y), (Ld, -hw, y), (Ld, hw, y), (0, hw, y)]],
            facecolor="#7fb8ff", edgecolor="#1f5fbf", alpha=0.65))
        for x in (0, Ld):
            ax.add_collection3d(Poly3DCollection(
                [[(x, u, w) for u, w in pe]], facecolor="#2f80ed",
                edgecolor="#1f5fbf", alpha=0.75))

    # contours des deux extrémités
    for x in (0, Ld):
        ax.plot([x] * len(pr), [u for u, _ in pr], [w for _, w in pr],
                color="#5a3e22", lw=1.4)

    ax.set_xlim(0, Ld)
    ax.set_ylim(-W / 2, W / 2)
    ax.set_zlim(0, h * 1.15)
    ax.set_box_aspect((Ld, W, h * 1.15))
    ax.set_xlabel("Longueur (schéma)")
    ax.set_ylabel("Largeur (m)")
    ax.set_zlabel("Hauteur (m)")
    ax.set_title(f"Fossé {t.lower()}  -  y = {y:.2f} m / h = {h:.2f} m")
    ax.view_init(elev=30, azim=-55)


# ----------------------------------------------------------------------
#  Interface (3 onglets : Accueil / Fossé / Erreurs)
# ----------------------------------------------------------------------
ERREURS = [
    ("Champ vide, zéro, valeur négative ou lettres (ex. b = -1)",
     "Toutes les valeurs doivent être des nombres positifs.",
     "Le calcul s'arrête : les résultats et le dessin restent ceux de la "
     "dernière saisie correcte.", "b", "-1"),
    ("Hauteur d'eau plus grande que la profondeur (ex. y = 2 pour h = 1)",
     "y > h : l'eau déborde, y est limité à h.",
     "Le calcul continue avec y = h : le fossé est plein, c'est son maximum.",
     "y", "2"),
    ("Manning n inhabituel (ex. n = 0,5)",
     "n inhabituel (en général 0,010 à 0,080).",
     "Le calcul se fait quand même, mais V et Q ne sont pas réalistes.",
     "n", "0.5"),
    ("Pente trop forte (ex. S = 0,5)",
     "Pente très forte (S > 0,1) : résultat à vérifier.",
     "Le calcul se fait quand même, mais la vitesse devient très grande.",
     "S", "0.5"),
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hydraulique - Calcul des fossés")
        self.geometry("1100x680")

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True)
        self.tab_accueil = ttk.Frame(self.nb)
        self.tab_fosse = ttk.Frame(self.nb)
        self.tab_err = ttk.Frame(self.nb)
        self.nb.add(self.tab_accueil, text="  Accueil  ")
        self.nb.add(self.tab_fosse, text="  Fossé  ")
        self.nb.add(self.tab_err, text="  Erreurs  ")

        self.construire_accueil()
        self.construire_fosse()
        self.construire_erreurs()

    # ---------------- onglet 1 : Accueil ----------------
    def construire_accueil(self):
        f = ttk.Frame(self.tab_accueil, padding=40)
        f.pack(expand=True)
        tk.Label(f, text="Hydraulique", font=("Arial", 54, "bold"),
                 fg="#1f6fe0").pack(pady=(10, 6))
        tk.Label(f, font=("Arial", 14), justify="center",
                 text="Calcule la vitesse, le débit et le volume d'eau d'un "
                      "fossé,\net regarde-le en 3D.").pack(pady=10)
        ttk.Button(f, text="Commencer le calcul",
                   command=lambda: self.nb.select(self.tab_fosse)).pack(pady=6)
        ttk.Button(f, text="Valeurs fausses : que se passe-t-il ?",
                   command=lambda: self.nb.select(self.tab_err)).pack()
        tk.Label(f, font=("Arial", 11), fg="#555", justify="center",
                 text="\n5 formes de fossé  -  formule de Manning  -  "
                      "dessin 3D").pack(pady=20)

    # ---------------- onglet 2 : Fossé ----------------
    def construire_fosse(self):
        gauche = ttk.Frame(self.tab_fosse, padding=12)
        gauche.pack(side="left", fill="y")

        ttk.Label(gauche, text="Type de fossé :",
                  font=("Arial", 11, "bold")).pack(anchor="w")
        self.type_var = tk.StringVar(value="Trapézoïdal")
        cb = ttk.Combobox(gauche, textvariable=self.type_var,
                          values=list(TYPES), state="readonly", width=24)
        cb.pack(anchor="w", pady=(2, 6))
        cb.bind("<<ComboboxSelected>>", lambda e: self.changer_type())

        self.info = ttk.Label(gauche, wraplength=290, foreground="#444",
                              justify="left")
        self.info.pack(anchor="w", pady=(0, 8))

        self.zone = ttk.Frame(gauche)
        self.zone.pack(anchor="w")
        self.entries = {}

        self.msg = tk.Label(gauche, fg="#d6453d", wraplength=300,
                            justify="left")
        self.msg.pack(anchor="w", pady=4)

        ttk.Button(gauche, text="Calculer et dessiner",
                   command=self.calculer).pack(pady=6, fill="x")

        self.res = tk.Text(gauche, width=40, height=12, state="disabled",
                           font=("Consolas", 10))
        self.res.pack()

        droite = ttk.Frame(self.tab_fosse)
        droite.pack(side="right", fill="both", expand=True)
        self.fig = Figure(figsize=(6, 5), dpi=100)
        self.ax = self.fig.add_subplot(111, projection="3d")
        self.canvas = FigureCanvasTkAgg(self.fig, master=droite)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.changer_type()

    def changer_type(self):
        t = self.type_var.get()
        self.info.config(text=TYPES[t]["info"])
        for w in self.zone.winfo_children():
            w.destroy()
        self.entries = {}
        champs = TYPES[t]["params"] + COMMUNS
        for i, (cle, txt, defaut) in enumerate(champs):
            ttk.Label(self.zone, text=txt).grid(row=i, column=0,
                                                sticky="w", pady=2)
            e = ttk.Entry(self.zone, width=10)
            e.insert(0, defaut)
            e.grid(row=i, column=1, padx=8)
            self.entries[cle] = e
        self.calculer()

    def calculer(self):
        t = self.type_var.get()
        try:
            v = {k: float(e.get().replace(",", "."))
                 for k, e in self.entries.items()}
            if min(v.values()) <= 0:
                raise ValueError
        except ValueError:
            self.msg.config(text="Toutes les valeurs doivent être des "
                                 "nombres positifs.")
            return

        p = {k: v[k] for k, _, _ in TYPES[t]["params"]}
        y, S, n, L = v["y"], v["S"], v["n"], v["L"]
        h = hauteur(t, p)
        msg = ""
        if y > h:
            y = h
            msg = "y > h : l'eau déborde, y est limité à h."
        if n < 0.01 or n > 0.2:
            msg += " n inhabituel (en général 0,010 à 0,080)."
        if S > 0.1:
            msg += " Pente très forte (S > 0,1) : résultat à vérifier."
        self.msg.config(text=msg.strip())
        r = calcul(t, p, y, S, n, L)

        regime = "fluvial" if r["Fr"] < 1 else "torrentiel"
        texte = (
            f"Section mouillée A  = {r['A']:.3f} m²\n"
            f"Périmètre mouillé P = {r['P']:.3f} m\n"
            f"Rayon hydraulique R = {r['R']:.3f} m\n"
            f"Largeur au miroir T = {r['T']:.3f} m\n"
            f"-----------------------------------\n"
            f"Vitesse V = {r['V']:.3f} m/s\n"
            f"Débit   Q = {r['Q']:.3f} m³/s\n"
            f"          = {r['Q'] * 1000:.1f} L/s\n"
            f"-----------------------------------\n"
            f"Volume d'eau (y)     = {r['vol_eau']:.2f} m³\n"
            f"Capacité max (plein) = {r['vol_max']:.2f} m³\n"
            f"Froude = {r['Fr']:.2f} ({regime})"
        )
        self.res.config(state="normal")
        self.res.delete("1.0", "end")
        self.res.insert("end", texte)
        self.res.config(state="disabled")

        dessiner(self.ax, t, p, y)
        self.canvas.draw()

    # ---------------- onglet 3 : Erreurs ----------------
    def construire_erreurs(self):
        f = ttk.Frame(self.tab_err, padding=20)
        f.pack(fill="both", expand=True)
        tk.Label(f, text="Valeur fausse : quelle erreur, et que se passe-t-il ?",
                 font=("Arial", 16, "bold")).grid(row=0, column=0,
                                                  columnspan=4, sticky="w")
        tk.Label(f, text="Clique sur « Tester » pour voir l'erreur dans "
                         "l'onglet Fossé.", fg="#555").grid(
            row=1, column=0, columnspan=4, sticky="w", pady=(0, 10))
        for j, titre in enumerate(("Ce que tu saisis", "Message affiché",
                                   "Ce qui se passe")):
            tk.Label(f, text=titre, font=("Arial", 10, "bold")).grid(
                row=2, column=j, sticky="w", padx=6)
        for i, (saisie, message, effet, cle, val) in enumerate(ERREURS):
            for j, txt in enumerate((saisie, message, effet)):
                tk.Label(f, text=txt, wraplength=290, justify="left",
                         anchor="nw").grid(row=3 + i, column=j, sticky="nw",
                                           padx=6, pady=8)
            ttk.Button(f, text="Tester",
                       command=lambda c=cle, x=val: self.essai(c, x)).grid(
                row=3 + i, column=3, padx=6)
        tk.Label(f, text="Virgule décimale (ex. 2,5) : acceptée, comme 2.5. "
                         "Aucun message.", fg="#555").grid(
            row=3 + len(ERREURS), column=0, columnspan=4, sticky="w",
            padx=6, pady=10)

    def essai(self, cle, val):
        self.type_var.set("Trapézoïdal")
        self.changer_type()
        self.entries[cle].delete(0, "end")
        self.entries[cle].insert(0, val)
        self.calculer()
        self.nb.select(self.tab_fosse)


if __name__ == "__main__":
    App().mainloop()
