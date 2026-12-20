import socket
import time

HOST = "0.0.0.0"
PORT = 6000
BUFFER_SIZE = 1024
TIMEOUT_SECONDS = 30          # remove players silent for this long

players = {}                  # addr -> {"name": str, "x": int, "y": int, "last": float}


def send(sock, addr, text):
    sock.sendto(text.encode(), addr)


def broadcast(sock, text, exclude=None):
    for addr in players:
        if addr != exclude:
            send(sock, addr, text)


def remove_inactive(sock):
    now = time.time()
    for addr in [a for a, p in players.items() if now - p["last"] > TIMEOUT_SECONDS]:
        name = players.pop(addr)["name"]
        print(f"[-] {name} timed out")
        broadcast(sock, f"INFO {name} timed out")


def handle(sock, data, addr):
    parts = data.decode(errors="ignore").strip().split(" ", 1)
    cmd = parts[0].upper()
    arg = parts[1] if len(parts) > 1 else ""

    if cmd == "JOIN":
        name = arg.strip() or f"Player{len(players) + 1}"
        players[addr] = {"name": name, "x": 0, "y": 0, "last": time.time()}
        print(f"[+] {name} joined from {addr}")
        send(sock, addr, f"INFO Welcome {name}! Players online: {len(players)}")
        broadcast(sock, f"INFO {name} joined the game", exclude=addr)
        return

    if addr not in players:                      # unknown sender
        send(sock, addr, "ERROR Send JOIN <name> first")
        return

    player = players[addr]
    player["last"] = time.time()
    name = player["name"]

    if cmd == "CHAT":
        print(f"[chat] {name}: {arg}")
        broadcast(sock, f"CHAT {name}: {arg}", exclude=addr)
    elif cmd == "MOVE":
        try:
            x, y = map(int, arg.split())
        except ValueError:
            send(sock, addr, "ERROR Usage: MOVE <x> <y>")
            return
        player["x"], player["y"] = x, y
        print(f"[move] {name} -> ({x}, {y})")
        broadcast(sock, f"MOVE {name} is now at ({x}, {y})", exclude=addr)
    elif cmd == "PING":
        send(sock, addr, f"PONG {arg}")          # echo the client's timestamp
    elif cmd == "LIST":
        info = ", ".join(f"{p['name']}({p['x']},{p['y']})" for p in players.values())
        send(sock, addr, f"INFO Players: {info}")
    elif cmd == "LEAVE":
        players.pop(addr)
        print(f"[-] {name} left")
        broadcast(sock, f"INFO {name} left the game")
    else:
        send(sock, addr, "ERROR Unknown command")


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)   # UDP socket
    sock.bind((HOST, PORT))
    sock.settimeout(1.0)
    print(f"UDP game server running on port {PORT} ...")
    try:
        while True:
            try:
                data, addr = sock.recvfrom(BUFFER_SIZE)
                handle(sock, data, addr)
            except socket.timeout:
                pass
            remove_inactive(sock)
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        sock.close()


if __name__ == "__main__":
    main()
