"""Runs blp.py in a real terminal window and saves a picture of the window after each part of the demo.
Usage: python3 shoot.py   (writes shots/1.png ... shots/N.png)"""
import os, pathlib, pty, re, select, subprocess, sys, time

ROLE = sys.argv[1] if len(sys.argv) > 1 else "capture"
VARIANT, SEED = "7", "7"
FLAG = pathlib.Path("shots/ready")
# each step continues the same program run; the screen is cleared between steps
STEPS = [
    # 1. unknown user, then the guideline's example session for the administrator
    ["Guest", "Administrator", "read", "4", "write", "4", "write", "3",
     "change", "NONCONFIDENTIAL", "write", "4", "change", "TOP SECRET"],
    # 2. lowest clearance: read up denied, blind write up allowed, change above maximum denied
    ["exit", "User1", "read", "2", "read", "4", "write", "3", "read", "3", "read", "9",
     "change", "SECRET"],
    # 3. SECRET subject: no read up, no write down
    ["exit", "User3", "read", "1", "read", "2", "read", "3", "write", "2", "write", "1"],
    # 4. System Z: read SECRET data, lower the active level, write it down
    ["exit", "User3", "read", "1", "write", "4", "change", "NONCONFIDENTIAL", "write", "4"],
    # 5. the leaked data is now readable by a NONCONFIDENTIAL subject
    ["exit", "User1", "read", "4", "read", "1", "exit", "quit"],
]


def drive():
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp("python3", ["python3", "blp.py", VARIANT, SEED])
    def pump():
        while select.select([fd], [], [], 0.3)[0]:
            try:
                os.write(1, os.read(fd, 4096))
            except OSError:
                return
    def pause(n):
        time.sleep(0.5)
        FLAG.write_text(str(n))
        while FLAG.exists():
            time.sleep(0.1)
        os.write(1, b"\033[2J\033[3J\033[H")
    os.write(1, f"$ python3 blp.py {VARIANT} {SEED}\r\n".encode())
    pump()
    for n, lines in enumerate(STEPS, 1):
        for line in lines:
            os.write(fd, (line + "\n").encode()); pump()
        pause(n)
    FLAG.write_text("done")


def capture():
    import gi
    gi.require_version("Gdk", "3.0"); gi.require_version("GdkX11", "3.0")
    from gi.repository import Gdk, GdkX11
    FLAG.parent.mkdir(exist_ok=True)
    FLAG.unlink(missing_ok=True)
    subprocess.Popen(["gnome-terminal", "--title=BLPDEMO", "--geometry=96x56", "--",
                      "python3", "shoot.py", "drive"])
    deadline = time.time() + 90
    while time.time() < deadline:
        if not FLAG.exists() or not FLAG.read_text():
            time.sleep(0.2); continue
        n = FLAG.read_text()
        if n == "done":
            break
        info = subprocess.run(["xwininfo", "-name", "BLPDEMO"], capture_output=True, text=True, check=True).stdout
        xid = int(re.search(r"Window id: (0x[0-9a-f]+)", info).group(1), 16)
        time.sleep(0.8)
        win = GdkX11.X11Window.foreign_new_for_display(Gdk.Display.get_default(), xid)
        win.focus(0); time.sleep(0.5)
        Gdk.pixbuf_get_from_window(win, 0, 0, win.get_width(), win.get_height()).savev(f"shots/{n}.png", "png", [], [])
        FLAG.unlink()
    FLAG.unlink(missing_ok=True)
    print(sorted(p.name for p in pathlib.Path("shots").glob("*.png")))


drive() if ROLE == "drive" else capture()
