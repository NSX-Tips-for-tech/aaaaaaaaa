import socket
import subprocess
import os
import psutil

HOST = "0.0.0.0"   # Listen on all local IPs
PORT = 2014
AUTH_KEY = "g"   # Simple safety auth

s = socket.socket()
s.bind((HOST, PORT))
s.listen(1)

print("Waiting for controller connection...")
conn, addr = s.accept()
print(f"Connected from {addr}")

# --- AUTH ---
key = conn.recv(1024).decode()
if key != AUTH_KEY:
    print("Unauthorized connection attempt.")
    conn.close()
    exit()

conn.send(b"AUTHORIZED")

while True:
    try:
        command = conn.recv(4096).decode()

        if command == "exit":
            break

        elif command == "open_cmd":
            subprocess.Popen("cmd", shell=True)
            conn.send(b"CMD opened.")

        elif command.startswith("open_tab"):
            url = command.replace("open_tab ", "")
            os.startfile(url)
            conn.send(b"Browser tab opened.")

        elif command == "list_processes":
            procs = "\n".join([p.name() for p in psutil.process_iter()])
            conn.send(procs.encode())

        elif command.startswith("kill "):
            proc_name = command.replace("kill ", "")
            killed = False
            for p in psutil.process_iter():
                if p.name().lower() == proc_name.lower():
                    p.kill()
                    killed = True
            if killed:
                conn.send(b"Process terminated.")
            else:
                conn.send(b"Process not found.")

        else:
            conn.send(b"Unknown command.")

    except:
        break

conn.close()
print("Connection closed.")
