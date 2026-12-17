import socket
import threading
import json
from datetime import datetime
import random

HOST = "127.0.0.1"
PORT = 12345

clients = {}          # username -> connection
clients_lock = threading.Lock()

def send_to(conn, obj):
    """Send one JSON message to one client."""
    data = (json.dumps(obj) + "\n").encode("utf-8")
    conn.sendall(data)

def broadcast(obj, exclude=None):
    """Send one JSON message to every client except exclude."""
    with clients_lock:
        targets = [c for c in clients.values() if c is not exclude]
    for conn in targets:
        try:
            send_to(conn, obj)
        except OSError:
            pass

def handle_command(conn, username, text):
    """Answer /time, /users, and /quote for one client."""
    if text == "/time":
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        send_to(conn, {"type": "system", "text": f"Server time: {now}"})
    elif text == "/users":
        with clients_lock:
            names = ", ".join(sorted(clients.keys()))
        send_to(conn, {"type": "system", "text": f"Online: {names}"})
    elif text == "/quote":
        try:
            with open("quotes.txt", "r", encoding="utf-8") as f:
                quotes = [line.strip() for line in f if line.strip()]
            quote = random.choice(quotes) if quotes else "No quotes found."
        except FileNotFoundError:
            quote = "quotes.txt is missing on the server."
        send_to(conn, {"type": "system", "text": quote})
    else:
        send_to(conn, {"type": "system", "text": "Unknown command. Try /time, /users, /quote, /quit."})

def handle_client(conn, addr):
    """Serve one client on its own thread."""
    username = None
    buffer = ""
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            buffer += data.decode("utf-8")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if not line.strip():
                    continue
                msg = json.loads(line)
                if msg.get("type") == "join":
                    username = msg.get("username", "guest")
                    with clients_lock:
                        clients[username] = conn
                    send_to(conn, {"type": "system", "text": f"Welcome, {username}. Commands: /time /users /quote /quit"})
                    broadcast({"type": "system", "text": f"{username} joined the chat."}, exclude=conn)
                elif msg.get("type") == "chat":
                    text = msg.get("text", "").strip()
                    if text.startswith("/"):
                        handle_command(conn, username, text)
                    elif text:
                        broadcast({"type": "chat", "username": username, "text": text}, exclude=conn)
    except (ConnectionResetError, OSError, json.JSONDecodeError):
        pass
    finally:
        if username:
            with clients_lock:
                clients.pop(username, None)
            broadcast({"type": "system", "text": f"{username} left the chat."})
        conn.close()

def handle_client(conn, addr):
    """Serve one client on its own thread."""
    username = None
    buffer = ""
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            buffer += data.decode("utf-8")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if not line.strip():
                    continue
                msg = json.loads(line)
                if msg.get("type") == "join":
                    username = msg.get("username", "guest")
                    with clients_lock:
                        clients[username] = conn
                    send_to(conn, {"type": "system", "text": f"Welcome, {username}. Commands: /time /users /quote /quit"})
                    broadcast({"type": "system", "text": f"{username} joined the chat."}, exclude=conn)
                elif msg.get("type") == "chat":
                    text = msg.get("text", "").strip()
                    if text.startswith("/"):
                        handle_command(conn, username, text)
                    elif text:
                        broadcast({"type": "chat", "username": username, "text": text}, exclude=conn)
    except (ConnectionResetError, OSError, json.JSONDecodeError):
        pass
    finally:
        if username:
            with clients_lock:
                clients.pop(username, None)
            broadcast({"type": "system", "text": f"{username} left the chat."})
        conn.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"PyLink server listening on {HOST}:{PORT}")
    try:
        while True:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()
    except KeyboardInterrupt:
        print("Server shutting down.")
    finally:
        server.close()

if __name__ == "__main__":
    main()