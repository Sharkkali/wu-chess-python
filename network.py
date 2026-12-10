"""Jeu en réseau WU CHESS — serveur et client TCP (stdlib socket).

Protocole : lignes JSON terminées par \n.
  Client -> Serveur : {"t":"move","uci":"e2e4"} | {"t":"chat","msg":"..."} | {"t":"hi"}
  Serveur -> Clients : idem, plus {"t":"reset"}, {"t":"start","color":"w"}
"""
import socket
import threading
import json


def _send(sock: socket.socket, obj: dict):
    try:
        sock.sendall((json.dumps(obj) + '\n').encode('utf-8'))
    except OSError:
        pass


def _recv_lines(sock: socket.socket, on_message):
    """Lit des lignes JSON sur le socket, appelle on_message(dict) pour chaque."""
    buf = b''
    try:
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            buf += chunk
            while b'\n' in buf:
                line, buf = buf.split(b'\n', 1)
                line = line.strip()
                if line:
                    try:
                        on_message(json.loads(line.decode('utf-8')))
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        pass
    except OSError:
        pass
    on_message({'t': '__disconnected__'})


class GameServer:
    """Héberge une partie : accepte 1 adversaire, relaie les coups et le chat."""

    def __init__(self, port: int = 0, on_event=None):
        self.port = port
        self.on_event = on_event or (lambda ev: None)
        self._sock = None
        self._clients = []
        self._running = False
        self._thread = None

    def start(self):
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(('0.0.0.0', self.port))
        self._sock.listen(2)
        self.port = self._sock.getsockname()[1]
        self._running = True
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()
        return self.port

    def _accept_loop(self):
        while self._running:
            try:
                conn, addr = self._sock.accept()
            except OSError:
                break
            self._clients.append(conn)
            self.on_event({'t': 'peer_joined', 'addr': str(addr)})
            if len(self._clients) == 2:
                _send(self._clients[0], {'t': 'start', 'color': 'w'})
                _send(self._clients[1], {'t': 'start', 'color': 'b'})
            threading.Thread(target=self._relay, args=(conn,), daemon=True).start()

    def _relay(self, sender: socket.socket):
        def on_msg(msg):
            for c in list(self._clients):
                if c is not sender:
                    _send(c, msg)
            self.on_event(msg)
        _recv_lines(sender, on_msg)
        if sender in self._clients:
            self._clients.remove(sender)
        self.on_event({'t': 'peer_left'})

    def send(self, obj: dict):
        for c in list(self._clients):
            _send(c, obj)

    def stop(self):
        self._running = False
        try:
            if self._sock:
                self._sock.close()
        except OSError:
            pass
        for c in list(self._clients):
            try:
                c.close()
            except OSError:
                pass


class GameClient:
    """Se connecte à un serveur de partie."""

    def __init__(self, host: str, port: int, on_message=None):
        self.host = host
        self.port = port
        self.on_message = on_message or (lambda m: None)
        self._sock = None
        self._thread = None

    def connect(self) -> bool:
        try:
            self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._sock.settimeout(10)
            self._sock.connect((self.host, self.port))
            self._sock.settimeout(None)
            self._thread = threading.Thread(target=_recv_lines, args=(self._sock, self.on_message), daemon=True)
            self._thread.start()
            return True
        except OSError:
            return False

    def send(self, obj: dict):
        if self._sock:
            _send(self._sock, obj)

    def close(self):
        try:
            if self._sock:
                self._sock.close()
        except OSError:
            pass
