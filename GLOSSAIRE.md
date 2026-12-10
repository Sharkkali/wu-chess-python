# 📖 GLOSSAIRE — WU CHESS (Python)

Lexique des termes vus dans ce projet, expliqués simplement.

---

## 🐍 PYTHON

| Terme | Explication simple |
|---|---|
| `venv` | Environnement virtuel : une "boîte" isolée par projet pour installer les bibliothèques sans polluer le système. Créé avec `python3 -m venv venv`. |
| `pip install` | Gestionnaire de paquets Python (comme un App Store pour le code). Ex: `pip install python-chess`. |
| `requirements.txt` | Fichier qui liste toutes les bibliothèques nécessaires au projet. On installe tout d'un coup avec `pip install -r requirements.txt`. |
| `import chess` | On importe une bibliothèque écrite par quelqu'un d'autre pour ne pas tout réinventer. |
| `__pycache__` | Dossier créé automatiquement par Python pour aller plus vite au démarrage. On l'ignore. |
| Module / fichier `.py` | Un fichier Python = un "module". Ex: `game.py`, `ui.py`. |
| `sys.path.insert(0, ...)` | Ajoute le dossier courant au "chemin de recherche" pour que Python trouve nos fichiers. |

## ♟️ ÉCHECS

| Terme | Explication simple |
|---|---|
| **FEN** | Chaîne de caractères qui décrit toute une position d'échiquier. Ex: `rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1` = position de départ. |
| **SAN** | Notation standard des coups : `e4`, `Nf3`, `O-O` (grand roque), `Qxf7#` (mat). |
| **UCI** | Autre notation, plus machine : `e2e4` (case départ → case arrivée). Utilisée sur le réseau. |
| **Minimax** | Algorithme de l'IA : elle imagine les coups futurs, en supposant que l'adversaire joue le meilleur coup. |
| **Élagage alpha-beta** | Optimisation du minimax qui ignore les branches inutiles → l'IA réfléchit plus profond, plus vite. |
| **PST** (Piece-Square Table) | Tableau de valeurs qui dit où chaque pièce est bien placée (ex: un cavalier au centre vaut mieux qu'au coin). |
| **Roque / En passant / Promotion** | Règles spéciales gérées automatiquement par `python-chess`. |

## 🖼️ INTERFACE GRAPHIQUE (tkinter)

| Terme | Explication simple |
|---|---|
| **Widget** | Un élément d'interface : bouton (`Button`), texte (`Label`), zone de dessin (`Canvas`)... |
| `tk.Tk()` | La fenêtre principale de l'application. |
| `tk.Toplevel()` | Une fenêtre secondaire (utilisée ici pour la partie, séparée du menu). |
| **Canvas** | Zone de dessin où on place des formes (`create_rectangle`, `create_image`, `create_text`). |
| `pack()` | Positionne un widget dans son conteneur (empilé verticalement/horizontalement). |
| `place(x, y)` | Positionne un widget à des coordonnées précises (utilisé pour le fond filigrane). |
| **Callback** | Fonction passée en paramètre, appelée plus tard par un événement (clic, touche...). Ex: `command=self._reset`. |
| `root.after(400, fonction)` | Exécute une fonction après 400 ms (utilisé pour faire réfléchir l'IA avec un délai). |
| `PhotoImage` | Charge une image PNG/GIF pour l'afficher dans tkinter. Les SVG ne sont pas supportés → on les convertit en PNG. |
| **Pillow (PIL)** | Bibliothèque de traitement d'images : redimensionner (`resize`), assombrir, convertir... |
| `withdraw()` / `deiconify()` | Cache / réaffiche une fenêtre. |

## 🌐 RÉSEAU

| Terme | Explication simple |
|---|---|
| **Socket TCP** | Un "tuyau" entre deux machines : `socket.socket()`, `connect()`, `send()`, `recv()`. |
| **Serveur / Client** | Le serveur attend des connexions (`bind`, `listen`, `accept`) ; le client se connecte (`connect`). |
| **Thread** | Fil d'exécution parallèle : le serveur écoute les messages réseau pendant que le jeu tourne. `threading.Thread(target=..., daemon=True)`. |
| **JSON** | Format texte pour échanger des données : `{"t": "move", "uci": "e2e4"}`. Sérialisé avec `json.dumps()`, lu avec `json.loads()`. |
| Protocole "ligne par ligne" | On envoie des messages JSON terminés par `\n`, le destinataire les découpe. |
| `SO_REUSEADDR` | Option socket pour pouvoir relancer le serveur tout de suite sur le même port. |

## 🛠️ OUTILS & CONCEPTS GÉNÉRAUX

| Terme | Explication simple |
|---|---|
| **VS Code** | Éditeur de code : explorateur de fichiers à gauche, code au centre, terminal en bas (`Ctrl+\``). `Ctrl+P` = ouvrir un fichier vite. |
| **Git** | Historique du projet : chaque `commit` est un point de sauvegarde nommé. `git add` → `git commit` → `git push`. |
| **Commit** | Un "snapshot" du code avec un message. Ex: `Fix: attendre chess.js`. |
| **API** | Interface d'un service distant qu'on appelle par HTTP. Ex: Lichess Cloud Eval (`https://lichess.org/api/cloud-eval?fen=...`). |
| **fetch / curl** | Récupérer des données sur internet (navigateur / terminal). |
| **Fichier statique** | Un site sans serveur : juste HTML/CSS/JS servis tels quels. |
| **CORS** | Règle de sécurité des navigateurs : en `file://`, les modules ESM sont bloqués. D'où le chargement de chess.js en script classique. |
| **ESM vs script classique** | `import/export` (modules modernes) vs `<script src>` / `window.X` (scripts classiques). Les modules sont bloqués en `file://`. |
| **TDZ** (Temporal Dead Zone) | En JS, accéder à une variable `let` avant sa déclaration plante tout le script. D'où les `var` en haut. |
| **Débogage** | Trouver pourquoi ça plante : lire le **traceback** (pile d'appels) de bas en haut, la dernière ligne dit l'erreur. |
| **Test headless** | Tester le code sans interface graphique (ex: jsdom pour le web, `root.withdraw()` pour tkinter). |

---

💡 **Astuce** : quand tu vois une erreur, lis le traceback **de bas en haut** — la dernière ligne contient le message d'erreur clair.
