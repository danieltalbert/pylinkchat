import socket
import threading
import json
import sys

HOST = "127.0.0.1"
PORT = 12345

def send_message(sock, obj):
    """Send one JSON message to the server."""
    data = (json.dumps(obj) + "\n").encode("utf-8")
    sock.sendall(data)

def receive_loop(sock):
    """Print incoming messages on a background thread."""
    buffer = ""
    try:
        while True:
            data = sock.recv(4096)
            if not data:
                print("Disconnected from server.")
                break
            buffer += data.decode("utf-8")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if not line.strip():
                    continue
                msg = json.loads(line)
                if msg.get("type") == "chat":
                    print(f"{msg.get('username')}: {msg.get('text')}")
                else:
                    print(msg.get("text", ""))
    except (ConnectionResetError, OSError):
        print("Connection closed.")

def main():
    username = input("Username: ").strip() or "guest"
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((HOST, PORT))
    except ConnectionRefusedError:
        print("Could not connect. Is the server running?")
        sys.exit(1)
    send_message(sock, {"type": "join", "username": username})
    thread = threading.Thread(target=receive_loop, args=(sock,), daemon=True)
    thread.start()
    try:
        while True:
            text = input()
            if text.strip() == "/quit":
                break
            if text.strip():
                send_message(sock, {"type": "chat", "text": text})
    except KeyboardInterrupt:
        pass
    finally:
        sock.close()
        print("Goodbye.")

if __name__ == "__main__":
    main()