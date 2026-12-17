# Overview

PyLink is a client-server chat program written to learn socket-level networking: how separate programs find each other, exchange messages reliably, and handle several users at once. The server runs in one terminal and each client runs in its own terminal. Start the server first with `python server.py`, then start each client with `python client.py`, enter a username, and type messages to chat. Commands: `/time` asks the server for its current time, `/users` lists connected users, `/quote` returns a random quote from a file on the server, and `/quit` disconnects.

My purpose was to close a gap in my networking knowledge. Almost everything I build talks over a network, but I had never written the socket-level code myself.

[Software Demo Video](http://youtube.link.goes.here)

# Network Communication

PyLink uses a client/server architecture. One server program accepts connections and relays messages between clients, posting join and leave notices. Each client sends requests and displays responses from the server.

Communication uses TCP on port 12345. The server listens on 127.0.0.1 for local testing.

Messages are JSON objects sent one per line. Each object has a `type` field: `join` carries the username when a client connects, `chat` carries message text, and `system` carries server notices and command responses. The newline marks the end of each JSON message in the TCP stream.

# Development Environment

Developed in Visual Studio Code on Windows, tested with the server and two clients running in separate terminals on one machine.

Written in Python using only the standard library: `socket` for TCP networking, `threading` so the server can serve multiple clients at once and each client can receive while typing, `json` for the message format, `datetime` for the /time command, and `random` for the /quote command.

# Useful Websites

* [Python socket documentation](https://docs.python.org/3/library/socket.html)
* [Python threading documentation](https://docs.python.org/3/library/threading.html)
* [Python json documentation](https://docs.python.org/3/library/json.html)

# Future Work

* Support connecting across different machines by making the host address configurable
* Add private direct messages between users
* Add message history so new users can see recent chat
