#!/usr/bin/env python3
"""tests/setup_window.py APPIMAGE: the download's setup window, used as a player would, with mouse clicks and keys, on a display
of its own (Xwayland inside the hidden one a test PC gives): an empty home folder with the game in its Games folder (one of the places setup looks), "Use the copy found
here", the build, then the music put in place as the notes say (one OGG in ~/.local/share/tdor3-native/game/MUSIC), Play, the
game's films skipped and Return in its menu. Pictures of each step in work/window. Exit 0 when the game counted the music track, drew its
menu and answered a key. GAME=<a folder holding the installed game and the CD's files, as the notes ask for>.
(From Off-Road: Redneck Racing's tests/setup_window.py.)"""
import ctypes, os, shutil, signal, subprocess, sys, tempfile, time
from ctypes import byref, c_int, c_uint, c_ulong, c_void_p, POINTER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'work', 'window')
APP = os.path.abspath(sys.argv[1])
GAME = os.environ['GAME']
OGG = os.environ.get('OGG') or os.path.join(GAME, 'MUSIC', 'Track02.ogg')
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
def say(*a): print('%6.1f' % (time.time() - t0), *a, flush=True)

r, w = os.pipe()
xw = subprocess.Popen(['Xwayland', '-displayfd', str(w), '-geometry', '1600x900', '-noreset'], pass_fds=[w],
                      stdout=subprocess.DEVNULL, stderr=open(OUT + '/xwayland.log', 'w'))
os.close(w)
DISPLAY = ':' + os.read(r, 16).decode().strip()
say('display', DISPLAY)

X = ctypes.CDLL('libX11.so.6'); T = ctypes.CDLL('libXtst.so.6')
X.XOpenDisplay.restype = c_void_p; X.XDefaultRootWindow.restype = c_ulong; X.XStringToKeysym.restype = c_ulong
X.XDefaultRootWindow.argtypes = [c_void_p]; X.XSync.argtypes = [c_void_p, c_int]
X.XQueryTree.argtypes = [c_void_p, c_ulong, POINTER(c_ulong), POINTER(c_ulong), POINTER(POINTER(c_ulong)), POINTER(c_uint)]
X.XGetGeometry.argtypes = [c_void_p, c_ulong, POINTER(c_ulong)] + [POINTER(c_int)] * 2 + [POINTER(c_uint)] * 4
X.XSetInputFocus.argtypes = [c_void_p, c_ulong, c_int, c_ulong]; X.XKeysymToKeycode.argtypes = [c_void_p, c_ulong]
T.XTestFakeMotionEvent.argtypes = [c_void_p, c_int, c_int, c_int, c_ulong]
T.XTestFakeButtonEvent.argtypes = T.XTestFakeKeyEvent.argtypes = [c_void_p, c_uint, c_int, c_ulong]
ERR = ctypes.CFUNCTYPE(c_int, c_void_p, c_void_p)(lambda d, e: 0); X.XSetErrorHandler(ERR)     # (a window that just closed)
d = X.XOpenDisplay(DISPLAY.encode()); root = X.XDefaultRootWindow(d)

def windows():
    """the visible windows of a real size: (id, x, y, width, height)"""
    a, b, kids, n = c_ulong(), c_ulong(), POINTER(c_ulong)(), c_uint()
    X.XQueryTree(d, root, byref(a), byref(b), byref(kids), byref(n)); out = []
    for i in range(n.value):
        x, y, wi, h, bo, de = c_int(), c_int(), c_uint(), c_uint(), c_uint(), c_uint()
        if X.XGetGeometry(d, kids[i], byref(a), byref(x), byref(y), byref(wi), byref(h), byref(bo), byref(de)) and wi.value > 300:
            out.append((kids[i], x.value, y.value, wi.value, h.value))
    return out
def click(x, y):
    T.XTestFakeMotionEvent(d, -1, x, y, 0); X.XSync(d, 0); time.sleep(.3)
    for down in (1, 0): T.XTestFakeButtonEvent(d, 1, down, 0); X.XSync(d, 0); time.sleep(.08)
def key(name):
    k = X.XKeysymToKeycode(d, X.XStringToKeysym(name.encode()))
    for down in (1, 0): T.XTestFakeKeyEvent(d, k, down, 0); X.XSync(d, 0); time.sleep(.12)
def shot(name):
    p = f'{OUT}/{name}.png'
    subprocess.run(['import', '-display', DISPLAY, '-window', 'root', p], timeout=30)
    return p
def differ(a, b):
    o = subprocess.run(['compare', '-metric', 'AE', '-fuzz', '4%', a, b, 'null:'], capture_output=True, text=True).stderr
    return float(o.split()[0])
def wait(what, test, secs):
    end = time.time() + secs
    while time.time() < end:
        v = test()
        if v: return v
        if app.poll() is not None and not played: break
        time.sleep(.5)
    shot('failed'); raise SystemExit(f'setup window: FAIL: {what} (program: {app.poll()})')

home = tempfile.mkdtemp(prefix='window-home.', dir=ROOT + '/work')
games = os.path.join(home, 'Games'); os.makedirs(games); os.symlink(GAME, os.path.join(games, 'Test Drive Off-Road 3'))
user = home + '/.local/share/tdor3-native'
env = {k: v for k, v in os.environ.items() if k not in ('WAYLAND_DISPLAY', 'XAUTHORITY') and not k.startswith(('XDG_DATA', 'XDG_CONFIG', 'XDG_CACHE', 'TDOR3_'))}
env.update(HOME=home, DISPLAY=DISPLAY, SDL_VIDEODRIVER='x11', SDL_VIDEO_DRIVER='x11')
played = 0          # (the setup program ends by itself once Play has started the game)
app = subprocess.Popen([APP], env=env, stdout=open(OUT + '/app.log', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
ok = 0
try:
    win = wait('no window', lambda: windows(), 60)[0]; time.sleep(2); say('window', win[1:]); shot('1-welcome')
    s = win[4] / 600
    click(int(win[1] + win[3] / 2), int(win[2] + 410 * s)); time.sleep(4); shot('2-copying')      # Use the copy found here
    log = user + '/setup.log'
    done = lambda: os.path.exists(user + '/bin/tdor3') and not os.path.exists(user + '/setup-work/build')
    time.sleep(15); shot('3-building'); wait('setup did not end', done, 1200); time.sleep(4); say('built'); shot('4-built')
    m = user + '/game/MUSIC'; say('MUSIC copied by setup:', os.path.exists(m))
    os.makedirs(m, exist_ok=True); shutil.copy(OGG, m + '/Track02.ogg')                           # the notes' music step
    before = {x[0] for x in windows()}; played = 1
    click(int(win[1] + win[3] / 2), int(win[2] + 474 * s))                                         # Play
    g = wait('the game opened no window', lambda: [x for x in windows() if x[0] not in before], 60)[0]; say('the game\'s window', g[1:])
    X.XSetInputFocus(d, g[0], 1, 0); time.sleep(6); shot('5-first-film')
    for i in range(4): key('Escape'); time.sleep(3)
    a = shot('6-menu'); time.sleep(1.5); a2 = shot('6-menu-later'); key('Return'); time.sleep(3); b = shot('7-menu-return')       # (Arcade: a new screen; Down's highlight barely shows)
    say('pixels changed with no key', differ(a, a2), 'after Return', differ(a2, b))
    if g[0] not in {x[0] for x in windows()}: raise SystemExit('setup window: FAIL: the game ended')
    if differ(a2, b) < 5 * differ(a, a2) + 2000: raise SystemExit('setup window: FAIL: the menu did not answer a key')
    lr = open(user + '/last-run.log', errors='replace').read() if os.path.exists(user + '/last-run.log') else ''
    music = [l.strip() for l in lr.splitlines() if 'CD music:' in l]; say('log:', music)
    if not any(' 1 audio tracks' in l for l in music): raise SystemExit('setup window: FAIL: the game did not count the music track')
    ok = 1
finally:
    if app.poll() is None: os.killpg(app.pid, signal.SIGTERM); time.sleep(3)
    try: os.killpg(app.pid, signal.SIGKILL)
    except ProcessLookupError: pass
    xw.terminate()
    for f in ('setup.log', 'last-run.log'):
        if os.path.exists(user + '/' + f): shutil.copy(user + '/' + f, OUT)
    subprocess.run(['find', user, '-maxdepth', '2', '-not', '-path', '*/game/*'])
print('setup window: PASS (the pictures still need a look)' if ok else 'setup window: FAIL')
