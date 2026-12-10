# ♟️ WU CHESS — version Python

Jeu d'échecs complet en **Python + tkinter**, avec l'ambiance Wu-Tang Clan.

## 🚀 Lancer

```bash
cd wu-chess-python
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/python main.py
```

## 🎮 Fonctionnalités

- **⚔ 2 joueurs local**
- **🤖 Contre l'IA** — 4 niveaux (minimax + tables d'évaluation)
- **🌐 Jeu en réseau** — héberger (serveur TCP) ou rejoindre (IP:port)
- **📖 Ouvertures Lichess** — 3 865 ouvertures, détection en temps réel
- **♟️ Règles complètes** — moteur `python-chess` (roque, en passant, promotion, mat/pat)

## 🌐 Jouer en ligne

1. L'hôte clique **« Héberger une partie en ligne »** → note l'IP:port affiché
2. Ouvrir le port sur la box (redirection de port) ou utiliser un tunnel (ngrok)
3. L'ami clique **« Rejoindre »** et entre l'IP:port

## 📁 Structure

```
wu-chess-python/
├── main.py            # menu + application
├── game.py            # IA (minimax) + statut
├── ui.py              # échiquier tkinter
├── network.py         # serveur/client TCP
├── openings.py        # ouvertures Lichess
├── openings-lichess.json
├── requirements.txt
└── assets/            # images (logo, hero, pièces)
```
