import socket
import threading
import time

SERVER_IP = "127.0.0.1"       # change to the server PC's IP on a real network
PORT = 6000
BUFFER_SIZE = 1024

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)   # UDP socket
server = (SERVER_IP, PORT)
running = True


def receive_loop():
    """Runs in a separate thread so messages can arrive at any time."""
    while running:
        try:
            data, _ = sock.recvfrom(BUFFER_SIZE)
        except OSError:
            break
        msg = data.decode()
        if msg.startswith("PONG"):
            rtt = (time.time() - float(msg.split()[1])) * 1000
            print(f"\n  Ping: {rtt:.2f} ms")
        else:
            print(f"\n  {msg}")


def send(text):
    sock.sendto(text.encode(), server)


def main():
    global running
    name = input("Enter your name: ").strip()
    send(f"JOIN {name}")
    threading.Thread(target=receive_loop, daemon=True).start()

    print("Type a message to chat. Commands: /move x y, /ping, /list, /quit")
    try:
        while True:
            line = input().strip()
            if not line:
                continue
            if line == "/quit":
                send("LEAVE")
                break
            elif line == "/ping":
                send(f"PING {time.time()}")
            elif line == "/list":
                send("LIST")
            elif line.startswith("/move"):
                send("MOVE " + line[5:].strip())
            else:
                send(f"CHAT {line}")
    except (EOFError, KeyboardInterrupt):
        send("LEAVE")
    finally:
        running = False
        sock.close()


if __name__ == "__main__":
    main()
