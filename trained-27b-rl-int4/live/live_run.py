#!/usr/bin/env python3
"""Live-visual entry for Fast-RUA LIBERO episodes (same official run.py, plus an onscreen viewer).

Routes the LIBERO simulator server through ``rua_harness.benches.libero.live_server`` (a real MuJoCo
window synced after every control step) and keeps the window open after the episode until the user
closes it.  Everything else - settings, records, Mode B service reuse - is the official harness.
"""
from __future__ import annotations

import subprocess
import sys

from rua_harness.benches.libero.session import LiberoSession
from rua_harness.benches.session import SimServer


def main() -> int:
    LiberoSession.server_module = "rua_harness.benches.libero.live_server"

    procs = []

    def close_keep_viewer(self):
        if self.sock is not None:
            try:
                if self.proc is not None and self.proc.poll() is None:
                    from rua_harness.benches import wire

                    self.sock.settimeout(30.0)
                    wire.send(self.sock, {"op": "close", "args": {}})
                    wire.recv(self.sock)
            except Exception:  # noqa: BLE001
                pass
            try:
                self.sock.close()
            except Exception:  # noqa: BLE001
                pass
            self.sock = None
        if self.proc is not None:
            procs.append(self.proc)
            self.proc = None

    SimServer.close = close_keep_viewer

    from rua_harness.benches import run

    rc = run.main(sys.argv[1:])

    for proc in procs:
        if proc.poll() is None:
            print("[live] episode finished — close the MuJoCo window (Esc/Q or its X button) to exit", flush=True)
        while proc.poll() is None:
            try:
                proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                continue
            except KeyboardInterrupt:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except Exception:  # noqa: BLE001
                    proc.kill()
                break
    return rc


if __name__ == "__main__":
    sys.exit(main())
