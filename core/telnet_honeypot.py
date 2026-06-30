"""
Telnet Honeypot — simulates a vulnerable IoT device's Telnet login.
Accepts connections, logs username/password attempts and any commands
typed afterwards, then disconnects.
"""

import socket
import threading
from datetime import datetime
from colorama import Fore, Style, init

from core import db, geoip

init(autoreset=True)

BANNER = b"\r\nWelcome to IoT-Gateway v2.1\r\n\r\n"
LOGIN_PROMPT = b"login: "
PASSWORD_PROMPT = b"Password: "
FAKE_SHELL_PROMPT = b"\r\n$ "
FAKE_LOGIN_FAIL = b"\r\nLogin incorrect\r\n\r\n"


def handle_client(conn, addr, port):
    ip_address = addr[0]
    try:
        conn.sendall(BANNER)
        conn.sendall(LOGIN_PROMPT)
        username = conn.recv(1024).decode(errors="ignore").strip()

        conn.sendall(PASSWORD_PROMPT)
        password = conn.recv(1024).decode(errors="ignore").strip()

        country, city = geoip.lookup_ip(ip_address)

        print(f"{Fore.RED}[ATTACK]{Style.RESET_ALL} {ip_address} -> "
              f"user='{username}' pass='{password}' "
              f"({country}/{city})")

        db.log_attack(ip_address, port, "telnet", username=username,
                       password=password, country=country, city=city)

        # Pretend login succeeded so attacker types commands (more data to log)
        conn.sendall(FAKE_SHELL_PROMPT)

        conn.settimeout(15)
        while True:
            try:
                data = conn.recv(1024)
                if not data:
                    break
                command = data.decode(errors="ignore").strip()
                if not command:
                    continue

                print(f"{Fore.YELLOW}[COMMAND]{Style.RESET_ALL} {ip_address} -> {command}")
                db.log_attack(ip_address, port, "telnet", username=username,
                               password=password, command=command,
                               country=country, city=city)

                if command.lower() in ("exit", "quit", "logout"):
                    break
                conn.sendall(FAKE_SHELL_PROMPT)
            except socket.timeout:
                break

    except Exception as e:
        print(f"{Fore.MAGENTA}[ERROR]{Style.RESET_ALL} {ip_address}: {e}")
    finally:
        conn.close()


def start_listener(port=2323, bind_ip="0.0.0.0"):
    """
    Start the Telnet honeypot listener.
    Default port 2323 (non-privileged) so it can run without root/admin.
    """
    db.init_db()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((bind_ip, port))
    sock.listen(20)

    print(f"{Fore.GREEN}[*] Honeypot listening on {bind_ip}:{port} (telnet){Style.RESET_ALL}")
    print(f"{Fore.GREEN}[*] Started at {datetime.utcnow().isoformat()} UTC{Style.RESET_ALL}\n")

    try:
        while True:
            conn, addr = sock.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr, port), daemon=True)
            thread.start()
    except KeyboardInterrupt:
        print(f"\n{Fore.CYAN}[*] Shutting down honeypot...{Style.RESET_ALL}")
    finally:
        sock.close()
