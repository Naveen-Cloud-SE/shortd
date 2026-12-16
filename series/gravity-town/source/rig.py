"""Blocky characters (original design) built from cubes with full rotation matrices.
Each part row: pos(3) scale(3) R columns(9) col(3) emit(1) = 19 floats."""
import math
import numpy as np


def Rx(a):
    c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def Ry(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def Rz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


I3 = np.eye(3)


class Parts:
    def __init__(self): self.rows = []
    def add(self, pos, scl, R, col, emit=0.0):
        self.rows.append(np.concatenate([pos, scl, R[:, 0], R[:, 1], R[:, 2], col, [emit]]))
    def array(self):
        return np.array(self.rows, np.float32) if self.rows else np.zeros((0, 19), np.float32)


HERO = dict(skin=(0.98, 0.80, 0.62), shirt=(1.0, 0.80, 0.12), stripe=(0.92, 0.18, 0.20), pants=(0.16, 0.30, 0.62),
            shoes=(0.90, 0.15, 0.18), hair=(0.10, 0.08, 0.10), tips=(0.15, 0.55, 1.0), backpack=(0.10, 0.70, 0.70),
            style="spiky", hat=None, blush=True)
HOLD_ARM = -1.2
HOLD_PIVOT = np.array([0.0, 1.62 - 0.8 * math.cos(HOLD_ARM), -0.8 * math.sin(HOLD_ARM)])  # hands in front, local


def character(P, root, yaw, look, pose=None, face=None, scale=1.0, detail=True):
    """pose: pitch, pivot, legL, legR, armL, armR, armLz, armRz, headY, headP, bob, crouch.
    face: emotion (neutral/smile/shock/scared/dizzy/laugh), blink (0 open..1 shut), mouth (0..1)."""
    p = dict(pitch=0.0, pivot=np.array([0, 0.92, 0]), legL=0.0, legR=0.0, armL=0.0, armR=0.0, armLz=0.0, armRz=0.0,
             headY=0.0, headP=0.0, bob=0.0, roll=0.0)
    if pose: p.update(pose)
    f = dict(emotion="neutral", blink=0.0, mouth=0.0)
    if face: f.update(face)
    root = np.array(root, float) + np.array([0, p["bob"], 0])
    Rb = Ry(yaw) @ Rz(p["roll"]) @ Rx(p["pitch"]); pv = np.asarray(p["pivot"], float); s = scale
    Rbody_lin = Ry(yaw) @ Rz(p["roll"])

    def W(local):  # local point -> world
        return root + Rbody_lin @ (s * (pv + Rx(p["pitch"]) @ (np.asarray(local, float) - pv)))

    def part(joint, Rj, off, size, col, emit=0.0):
        c = np.asarray(joint, float) + Rj @ np.asarray(off, float)
        P.add(W(c), s * np.asarray(size, float), Rb @ Rj, col, emit)

    sk, sh, pa = look["skin"], look["shirt"], look["pants"]
    # legs + shoes
    for side, a in ((-1, p["legL"]), (1, p["legR"])):
        j = (side * 0.21, 0.92, 0); R = Rx(a)
        part(j, R, (0, -0.42, 0), (0.38, 0.84, 0.42), pa)
        part(j, R, (0, -0.86, 0.05), (0.40, 0.14, 0.52), look["shoes"])
    # torso
    part((0, 0.92, 0), I3, (0, 0.41, 0), (0.86, 0.82, 0.44), sh)
    if detail and look.get("stripe"):
        part((0, 0.92, 0), I3, (0, 0.45, 0.222), (0.87, 0.13, 0.01), look["stripe"])
    if look.get("coat"):
        part((0, 0.92, 0), I3, (0, 0.0, 0.0), (0.9, 0.5, 0.48), (0.97, 0.97, 0.97))
    if look.get("backpack"):
        part((0, 0.92, 0), I3, (0, 0.42, -0.33), (0.62, 0.64, 0.22), look["backpack"])
        part((0, 0.92, 0), I3, (0, 0.30, -0.45), (0.44, 0.28, 0.06), np.array(look["backpack"]) * 0.75)
    # arms
    for side, a, az in ((-1, p["armL"], p["armLz"]), (1, p["armR"], p["armRz"])):
        j = (side * 0.61, 1.62, 0); R = Rx(a) @ Rz(side * az)
        part(j, R, (0, -0.34, 0), (0.36, 0.70, 0.40), sh)
        part(j, R, (0, -0.79, 0), (0.33, 0.20, 0.36), sk)
    # head
    hj = (0, 1.74, 0); Rh = Ry(p["headY"]) @ Rx(p["headP"])
    part(hj, Rh, (0, 0.31, 0), (0.68, 0.62, 0.62), sk)
    hc = look["hair"]
    if look.get("style") == "spiky":
        part(hj, Rh, (0, 0.65, -0.02), (0.74, 0.14, 0.68), hc)
        part(hj, Rh, (0, 0.42, -0.31), (0.72, 0.52, 0.10), hc)
        for sx in (-0.35, 0.35): part(hj, Rh, (sx, 0.50, -0.05), (0.06, 0.34, 0.62), hc)
        for i, x in enumerate((-0.26, -0.09, 0.09, 0.26)):
            R2 = Rh @ Rx(-0.55) @ Rz(0.25 * (x / 0.26))
            c = np.array(hj) + Rh @ np.array([x, 0.66, 0.24]); P.add(W(c), s * np.array([0.17, 0.15, 0.24]), Rb @ R2, look["tips"] if i == 2 else hc)
        for i, x in enumerate((-0.2, 0.05, 0.25)):
            R2 = Rh @ Rx(0.5) @ Rz(-0.3 + 0.3 * i)
            c = np.array(hj) + Rh @ np.array([x, 0.76, -0.12]); P.add(W(c), s * np.array([0.16, 0.24, 0.16]), Rb @ R2, hc)
    elif look.get("style") == "bob":
        part(hj, Rh, (0, 0.64, -0.02), (0.76, 0.16, 0.7), hc)
        part(hj, Rh, (0, 0.33, -0.33), (0.76, 0.74, 0.12), hc)
        for sx in (-0.37, 0.37): part(hj, Rh, (sx, 0.36, -0.06), (0.08, 0.66, 0.58), hc)
        part(hj, Rh, (0, 0.55, 0.30), (0.72, 0.12, 0.06), hc)
    elif look.get("style") == "short":
        part(hj, Rh, (0, 0.64, -0.02), (0.72, 0.12, 0.66), hc)
        part(hj, Rh, (0, 0.45, -0.31), (0.70, 0.40, 0.08), hc)
    if look.get("hat") is not None:
        part(hj, Rh, (0, 0.66, 0.02), (0.84, 0.05, 0.84), look["hat"])
        part(hj, Rh, (0, 0.79, 0), (0.52, 0.24, 0.52), look["hat"])
    # face
    em = f["emotion"]; op = 1.0 - f["blink"]
    if em == "dizzy": op = 0.15
    eye_h = 0.16 if em in ("shock", "scared") else 0.14
    for side in (-1, 1):
        x = side * 0.15
        part(hj, Rh, (x, 0.34, 0.312), (0.10 if em != "shock" else 0.12, max(0.012, eye_h * op), 0.02), (0.07, 0.06, 0.09))
        if op > 0.5 and detail:
            part(hj, Rh, (x - 0.02, 0.38, 0.323), (0.04, 0.04, 0.01), (1, 1, 1), 0.3)
        ba = {"neutral": 0.0, "smile": 0.05, "laugh": 0.08, "shock": 0.0, "scared": 0.35, "dizzy": 0.2}.get(em, 0)
        by = 0.50 if em in ("shock", "scared") else 0.47
        R2 = Rh @ Rz(-side * ba)
        c = np.array(hj) + Rh @ np.array([x, by, 0.312]); P.add(W(c), s * np.array([0.15, 0.035, 0.02]), Rb @ R2, (0.12, 0.08, 0.06))
        if look.get("blush") and detail:
            part(hj, Rh, (side * 0.245, 0.25, 0.312), (0.09, 0.045, 0.01), (1.0, 0.55, 0.6))
    m = f["mouth"]; mc = (0.42, 0.06, 0.10)
    if em in ("shock", "scared"):
        part(hj, Rh, (0, 0.16, 0.312), (0.11 + 0.03 * m, 0.08 + 0.07 * m, 0.02), mc)
    elif em in ("smile", "laugh"):
        part(hj, Rh, (0, 0.17, 0.312), (0.20 + 0.03 * m, 0.035 + 0.09 * m + (0.04 if em == "laugh" else 0), 0.02), mc)
        for side in (-1, 1):
            R2 = Rh @ Rz(side * 0.6); c = np.array(hj) + Rh @ np.array([side * 0.11, 0.19, 0.312])
            P.add(W(c), s * np.array([0.06, 0.03, 0.02]), Rb @ R2, mc)
    elif em == "dizzy":
        for i in range(3):
            part(hj, Rh, (-0.08 + 0.08 * i, 0.16 + 0.02 * (i % 2), 0.312), (0.08, 0.03, 0.02), mc)
    else:
        part(hj, Rh, (0, 0.17, 0.312), (0.13 + 0.02 * m, 0.03 + 0.08 * m, 0.02), mc)
    return W(np.array(hj) + Rh @ np.array([0, 0.62, 0]))  # head top


# ---------------- poses
def walk_pose(phase, amp=0.65, run=False):
    a = math.sin(phase); k = 1.55 if run else 1.0
    return dict(legL=amp * k * a, legR=-amp * k * a, armL=-0.85 * amp * k * a, armR=0.85 * amp * k * a,
                bob=0.06 * k * abs(math.cos(phase)), pitch=0.22 if run else 0.0)


def hold_pose(float_k=0.0, t=0.0, seed=0.0):
    th = 1.42 * float_k + 0.10 * float_k * math.sin(t * 2.6 + seed)
    fl = 0.35 * float_k * math.sin(t * 5 + seed)
    return dict(armL=HOLD_ARM, armR=HOLD_ARM, armLz=0.10, armRz=0.10, pitch=th, pivot=HOLD_PIVOT,
                legL=fl, legR=-fl, headP=-1.15 * float_k)
