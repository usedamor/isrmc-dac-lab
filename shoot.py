"""Runs dac.py in a real terminal window and saves a picture of that window after each part of the demo."""
import os, pathlib, pty, re, select, subprocess, sys, time

ROLE = sys.argv[1] if len(sys.argv) > 1 else "capture"
FLAG = pathlib.Path("shots/ready")
import demo
P = demo.plan()
STEPS = P["steps"]
ARGS = [str(demo.VARIANT), str(P["seed"])]

def drive():
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp("python3", ["python3", "dac.py", *ARGS])
    def pump():
        while select.select([fd], [], [], 0.3)[0]:
            os.write(1, os.read(fd, 4096))
    def pause(n):
        time.sleep(0.5)
        FLAG.write_text(str(n))
        while FLAG.exists():
            time.sleep(0.1)
        os.write(1, b"\033[2J\033[3J\033[H")
    os.write(1, ("$ python3 dac.py " + " ".join(ARGS) + "\r\n").encode())
    pump(); pause(1)
    for n, lines in enumerate(STEPS, 2):
        for line in lines:
            os.write(fd, (line + "\n").encode()); pump()
        pause(n)
    FLAG.write_text("done")

def capture():
    import gi
    gi.require_version("Gdk", "3.0"); gi.require_version("GdkX11", "3.0")
    from gi.repository import Gdk, GdkX11
    FLAG.unlink(missing_ok=True)
    subprocess.Popen(["gnome-terminal", "--title=DACDEMO", "--geometry=118x30", "--",
                      "python3", "shoot.py", "drive"])
    deadline = time.time() + 60
    while time.time() < deadline:
        if not FLAG.exists() or not FLAG.read_text():
            time.sleep(0.2); continue
        n = FLAG.read_text()
        if n == "done":
            break
        info = subprocess.run(["xwininfo", "-name", "DACDEMO"], capture_output=True, text=True, check=True).stdout
        xid = int(re.search(r"Window id: (0x[0-9a-f]+)", info).group(1), 16)
        time.sleep(0.8)
        win = GdkX11.X11Window.foreign_new_for_display(Gdk.Display.get_default(), xid)
        win.focus(0); time.sleep(0.5)
        Gdk.pixbuf_get_from_window(win, 0, 0, win.get_width(), win.get_height()).savev(f"shots/{n}.png", "png", [], [])
        FLAG.unlink()
    print(sorted(p.name for p in pathlib.Path("shots").glob("*.png")))

drive() if ROLE == "drive" else capture()
