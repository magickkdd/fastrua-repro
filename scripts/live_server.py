"""Live onscreen viewer entry for LIBERO episodes (same server as ``.server`` + a real MuJoCo window).

The episode side starts this module in place of ``.server`` when a live window is wanted: the
simulator env-file sets ``MUJOCO_GL=glfw`` and the shell exports ``DISPLAY``.  After every control
step the MuJoCo passive viewer is re-synced, so motion is shown in the window while it happens.
When the episode closes the scene stays alive and the window remains open until the user closes it.
"""
from __future__ import annotations

import socket
import sys
import time

from ..armserver import serve
from .server import Server


class LiveServer(Server):
    def __init__(self):
        super().__init__()
        self.viewer = None

    def open(self, **args):
        out = super().open(**args)
        self._open_viewer()
        return out

    def _open_viewer(self):
        import mujoco.viewer

        sim = self.sim
        if sim is None:
            return
        try:
            self.viewer = mujoco.viewer.launch_passive(sim.model, sim.data)
        except Exception as exc:  # noqa: BLE001 - keep the episode running if no display is reachable
            self.viewer = None
            print(f"[live_server] viewer failed to open: {type(exc).__name__}: {exc}", flush=True)
            return
        viewer = self.viewer
        original_step = sim.step

        def step_with_view(action):
            ok = original_step(action)
            try:
                if viewer.is_running():
                    viewer.sync()
            except Exception:  # noqa: BLE001 - a closed window must not break the episode
                pass
            return ok

        sim.step = step_with_view  # instance attribute shadows the class method
        try:
            if viewer.is_running():
                viewer.sync()
        except Exception:  # noqa: BLE001
            pass
        print("[live_server] MuJoCo viewer window opened", flush=True)

    def op_close(self):
        # keep the simulation (model/data) alive so the window can keep rendering the final state
        self.robot = None
        return {}


def main(argv: list[str]) -> None:
    server = LiveServer()
    sock = socket.socket(fileno=int(argv[0]))
    try:
        serve(sock, server)  # returns after the episode's `close` op (or when the peer goes away)
    finally:
        sock.close()
    viewer = server.viewer
    if viewer is not None:
        try:
            while viewer.is_running():
                viewer.sync()
                time.sleep(0.05)
        except KeyboardInterrupt:
            pass
        try:
            viewer.close()
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main(sys.argv[1:])
