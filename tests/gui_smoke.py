"""
Drive the real window against a local iperf3 server (needs a display and a working iperf3).
Not part of the unit tests: python tests/gui_smoke.py [path to iperf3]
"""

import os
import subprocess
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import iperf3_gui as g

boxes: list[tuple] = []
for name in ("showinfo", "showwarning", "showerror", "askyesno"):
    setattr(g.messagebox, name, lambda *a, _n=name, **k: boxes.append((_n, *a)))


def shot(name: str) -> None:
    """Mac only: save a picture when SHOTS names a folder."""
    if sys.platform == "darwin" and os.environ.get("SHOTS"):
        subprocess.run(["screencapture", "-x", os.path.join(os.environ["SHOTS"], name + ".png")])


def steps(app: g.Iperf3GUI, iperf3: str):
    """Each yield is a condition the main loop waits for."""
    text = lambda: app.output.get("1.0", "end")
    idle = lambda: str(app.run_btn["state"]) == "normal" and "--- Finished (exit code" in text()

    def fresh() -> None:
        app._clear_output()
        app.run_btn.invoke()

    app.exe_var.set(iperf3)
    app._list_btn.invoke()
    yield "server list update", lambda: app._catalog_source == "just updated"

    app._show_options()
    opened = time.monotonic()
    yield "options window", lambda: app._opts_window is None or (
        app._opts_window.winfo_viewable() and time.monotonic() > opened + 2)
    shot("options")
    if app._opts_window is not None:
        app._opts_window.withdraw()

    server = subprocess.Popen([iperf3, "-s", "-p", "5207"], stdout=subprocess.DEVNULL)
    try:
        time.sleep(1)
        app.host_var.set("127.0.0.1")
        app.port_var.set("5207")
        app.time_var.set("2")
        fresh()
        yield "guided TCP test", lambda: idle() and "(exit code 0)" in text() and "receiver" in text()
        shot("results")

        app.udp_var.set(True)
        fresh()
        yield "guided UDP test", lambda: idle() and "(exit code 0)" in text() and "Jitter" in text()
        app.udp_var.set(False)

        app.time_var.set("30")
        fresh()
        yield "long test started", lambda: "Mbits/sec" in text() or "Gbits/sec" in text()
        assert idle() is False, "results were not shown live"
        shot("running")
        app.stop_btn.invoke()
        yield "Stop", idle

        app.command_mode_var.set("manual")
        app.manual_cmd.delete("1.0", "end")
        app.manual_cmd.insert("end", 'iperf3 -c 127.0.0.1 -p 5207 -t 1 -T "two words"')
        fresh()
        yield "manual mode", lambda: idle() and "(exit code 0)" in text() and "two words" in text()
    finally:
        server.terminate()
        server.wait()

    app.command_mode_var.set("guided")
    app.mode_var.set("server")
    app.port_var.set("5208")
    fresh()
    yield "server mode listening", lambda: "listening on 5208" in text()
    rc = subprocess.run([iperf3, "-c", "127.0.0.1", "-p", "5208", "-t", "1"], stdout=subprocess.DEVNULL).returncode
    assert rc == 0, f"client against the app's server mode: exit code {rc}"
    child = app._proc
    app.destroy()
    child.wait(timeout=10)
    print("ok: closing the app stops its iperf3 server", flush=True)


def main() -> int:
    if len(sys.argv) > 1:
        os.environ["PATH"] = os.path.dirname(sys.argv[1]) + os.pathsep + os.environ["PATH"]
    app = g.Iperf3GUI()
    iperf3 = sys.argv[1] if len(sys.argv) > 1 else app.exe_var.get()
    run = steps(app, iperf3)
    state = {"what": None, "check": lambda: True, "deadline": 0.0, "result": 1}

    def tick() -> None:
        try:
            if state["check"]():
                if state["what"]:
                    print("ok:", state["what"], flush=True)
                state["what"], state["check"] = next(run)
                state["deadline"] = time.monotonic() + 40
            elif time.monotonic() > state["deadline"]:
                raise TimeoutError(f"{state['what']}\n{app.output.get('1.0', 'end')}")
            app.after(100, tick)
        except StopIteration:
            state["result"] = 0
        except Exception:
            traceback.print_exc()
            run.close()
            app.destroy()

    app.after(500, tick)
    app.mainloop()
    if boxes:
        print("Unexpected message boxes:", boxes)
        return 1
    return state["result"]


if __name__ == "__main__":
    sys.exit(main())
