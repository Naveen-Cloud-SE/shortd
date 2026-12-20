"""brick3d: dark sci-fi brick-toy renderer for "Never Wake the Humans" (Lego-style version).
Headless OpenGL (moderngl + EGL/llvmpipe). Everything is built from instanced boxes and studded cylinders:
glossy ABS shading, shadow map, cold key light + teal rim, bloom on emissive bricks, tilt-shift macro blur,
12 fps stop-motion stepping. Scenes add parts with S.box/S.cyl/S.brick and minifig-style figures with fig()/alien().
Original toy-brick designs only: no logos, no licensed characters."""
import math, numpy as np, cv2, moderngl

W, H = 1080, 1920
SM = 3072


def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
I3 = np.eye(3)


# ------------------------------------------------------------------ meshes (pos, nrm, col) unit size
def box_mesh():
    v = []
    for ax in range(3):
        for sgn in (-1, 1):
            n = np.zeros(3); n[ax] = sgn
            u = np.zeros(3); u[(ax + 1) % 3] = 1; w = np.zeros(3); w[(ax + 2) % 3] = 1
            c = n * 0.5; q = [c - u * .5 - w * .5, c + u * .5 - w * .5, c + u * .5 + w * .5, c - u * .5 + w * .5]
            for i in (0, 1, 2, 0, 2, 3): v.append(np.concatenate([q[i], n, (1, 1, 1)]))
    return np.array(v, np.float32)


def cyl_mesh(n=16):
    v = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p0 = np.array([math.cos(a0) * .5, 0, math.sin(a0) * .5]); p1 = np.array([math.cos(a1) * .5, 0, math.sin(a1) * .5])
        n0 = np.array([math.cos(a0), 0, math.sin(a0)]); n1 = np.array([math.cos(a1), 0, math.sin(a1)])
        lo, hi = np.array([0, -.5, 0]), np.array([0, .5, 0])
        for p, nn in ((p0 + lo, n0), (p1 + lo, n1), (p1 + hi, n1), (p0 + lo, n0), (p1 + hi, n1), (p0 + hi, n0)):
            v.append(np.concatenate([p, nn, (1, 1, 1)]))
        for p in (hi, p1 + hi, p0 + hi): v.append(np.concatenate([p, (0, 1, 0), (1, 1, 1)]))
        for p in (lo, p0 + lo, p1 + lo): v.append(np.concatenate([p, (0, -1, 0), (1, 1, 1)]))
    return np.array(v, np.float32)


# ------------------------------------------------------------------ GL
VS = """#version 330
uniform mat4 u_vp; uniform mat4 u_lvp;
in vec3 in_pos; in vec3 in_nrm; in vec3 in_col;
in vec3 i_pos; in vec3 i_scl; in vec3 i_c0; in vec3 i_c1; in vec3 i_c2; in vec3 i_col; in float i_emit;
out vec3 v_w; out vec3 v_n; out vec3 v_c; out vec4 v_l; out float v_e; out vec3 v_lp;
void main(){ mat3 R=mat3(i_c0,i_c1,i_c2); vec3 w=R*(in_pos*i_scl)+i_pos; v_w=w; v_n=normalize(R*(in_nrm/i_scl));
 v_c=in_col*i_col; v_e=i_emit; v_l=u_lvp*vec4(w,1.0); v_lp=in_pos; gl_Position=u_vp*vec4(w,1.0); }"""
FS = """#version 330
uniform vec3 u_key, u_keyc, u_rim, u_rimc, u_eye, u_fogc, u_amb; uniform float u_fogd, u_bright;
uniform sampler2DShadow u_sm; uniform vec2 u_res;
in vec3 v_w; in vec3 v_n; in vec3 v_c; in vec4 v_l; in float v_e; in vec3 v_lp; out vec4 f;
float shadow(){ vec3 p=v_l.xyz/v_l.w*0.5+0.5; if(p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0||p.z>1.0) return 1.0;
 float s=0.0; vec2 d=vec2(1.0/3072.0);
 for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++) s+=texture(u_sm, vec3(p.xy+vec2(i,j)*d*1.4, p.z-0.0012));
 return s/9.0; }
float hash(vec3 p){ return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453); }
void main(){ vec3 V=normalize(u_eye-v_w); vec3 n=normalize(v_n); if(dot(n,V)<0.0) n=-n;
 float sh=shadow(); float dist=length(u_eye-v_w);
 // micro-scratches on the plastic
 float sc=hash(floor(v_w*vec3(9.0,9.0,9.0))); vec3 base=v_c*(0.96+0.06*sc);
 float dif=max(dot(n,u_key),0.0)*sh; float rim=pow(1.0-max(dot(n,V),0.0),2.5)*max(dot(n,u_rim),0.0);
 vec3 h=normalize(V+u_key); float spec=pow(max(dot(n,h),0.0),70.0)*0.55*sh + pow(max(dot(n,h),0.0),12.0)*0.06;
 vec3 c=base*(u_amb+dif*u_keyc) + spec*u_keyc + rim*u_rimc*0.9 + base*v_e*1.6;
 c=mix(c,u_fogc,1.0-exp(-dist*u_fogd)); f=vec4(c*u_bright,1.0); }"""
SVS = """#version 330
uniform mat4 u_lvp; in vec3 in_pos; in vec3 i_pos; in vec3 i_scl; in vec3 i_c0; in vec3 i_c1; in vec3 i_c2;
void main(){ vec3 w=mat3(i_c0,i_c1,i_c2)*(in_pos*i_scl)+i_pos; gl_Position=u_lvp*vec4(w,1.0); }"""
SKYV = "#version 330\nin vec2 p; out vec2 q; void main(){ q=p; gl_Position=vec4(p,0.9999,1.0); }"
SKYF = """#version 330
uniform mat4 u_ivp; uniform vec3 u_eye, u_top, u_bot; uniform float u_stars, u_bright; in vec2 q; out vec4 f;
float hash(vec3 p){ return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453); }
void main(){ vec4 a=u_ivp*vec4(q,1.0,1.0); vec3 d=normalize(a.xyz/a.w-u_eye);
 vec3 c=mix(u_bot,u_top,clamp(d.y*0.5+0.5,0.0,1.0));
 vec3 g=floor(d*420.0); float s=step(0.9975,hash(g)); float tw=0.5+0.5*hash(g+1.0);
 c+=vec3(0.85,0.95,1.0)*s*tw*u_stars;
 c+=vec3(0.10,0.35,0.45)*pow(max(dot(d,normalize(vec3(-0.5,0.4,-1.0))),0.0),6.0)*0.35*u_stars;
 f=vec4(c*u_bright,1.0); }"""

ctx = moderngl.create_standalone_context(backend="egl")
prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
sprog = ctx.program(vertex_shader=SVS, fragment_shader="#version 330\nvoid main(){}")
skyp = ctx.program(vertex_shader=SKYV, fragment_shader=SKYF)


class Inst:
    def __init__(self, mesh, cap=40000):
        self.vbo = ctx.buffer(mesh.tobytes()); self.ibo = ctx.buffer(reserve=cap * 76, dynamic=True); self.n = 0; self.cap = cap
        fmt = (self.ibo, "3f 3f 3f 3f 3f 3f 1f/i", "i_pos", "i_scl", "i_c0", "i_c1", "i_c2", "i_col", "i_emit")
        self.vao = ctx.vertex_array(prog, [(self.vbo, "3f 3f 3f", "in_pos", "in_nrm", "in_col"), fmt])
        self.svao = ctx.vertex_array(sprog, [(self.vbo, "3f 24x", "in_pos"), (self.ibo, "3f 3f 3f 3f 3f 16x/i", "i_pos", "i_scl", "i_c0", "i_c1", "i_c2")])
    def set(self, rows):
        self.n = min(len(rows), self.cap)
        if self.n: self.ibo.write(np.asarray(rows[: self.n], np.float32).tobytes())


BOX = Inst(box_mesh()); CYL = Inst(cyl_mesh(32))
sm_tex = ctx.depth_texture((SM, SM)); sm_tex.compare_func = "<="; sm_tex.repeat_x = False; sm_tex.repeat_y = False
sm_fbo = ctx.framebuffer(depth_attachment=sm_tex)
ms_fbo = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H), samples=4)], depth_attachment=ctx.depth_renderbuffer((W, H), samples=4))
rs_fbo = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H))])
quad = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], np.float32).tobytes())
sky_vao = ctx.vertex_array(skyp, [(quad, "2f", "p")])


def persp(fovy, asp, n, f):
    t = 1 / math.tan(math.radians(fovy) / 2)
    return np.array([[t / asp, 0, 0, 0], [0, t, 0, 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]])


def ortho(l, r, b, t, n, f):
    return np.array([[2 / (r - l), 0, 0, -(r + l) / (r - l)], [0, 2 / (t - b), 0, -(t + b) / (t - b)], [0, 0, -2 / (f - n), -(f + n) / (f - n)], [0, 0, 0, 1]])


def lookat(eye, tgt, up=(0, 1, 0), roll=0.0):
    eye, tgt = np.array(eye, float), np.array(tgt, float)
    f = tgt - eye; f /= np.linalg.norm(f); s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    if roll: s, u = s * math.cos(roll) + u * math.sin(roll), u * math.cos(roll) - s * math.sin(roll)
    M = np.eye(4); M[0, :3], M[1, :3], M[2, :3] = s, u, -f; M[:3, 3] = -M[:3, :3] @ eye
    return M


def gl(m): return m.T.astype("f4").tobytes()


# ------------------------------------------------------------------ scene
class Scene:
    def __init__(self):
        self.box = []; self.cyl = []; self.lights = []   # lights: (world pos, radius px at 1 unit, col, a) -> screen glows
    def _row(self, pos, scl, R, col, emit):
        return np.concatenate([pos, scl, R[:, 0], R[:, 1], R[:, 2], col, [emit]])
    def boxp(self, pos, size, col, R=I3, emit=0.0): self.box.append(self._row(np.asarray(pos, float), np.asarray(size, float), R, col, emit))
    def cylp(self, pos, size, col, R=I3, emit=0.0): self.cyl.append(self._row(np.asarray(pos, float), np.asarray(size, float), R, col, emit))
    def stud(self, pos, col, R=I3, r=0.6, emit=0.0):
        p = np.asarray(pos, float) + R @ np.array([0, 0.09, 0]); self.cylp(p, (r, 0.18, r), col, R, emit)
    def brick(self, pos, w, d, col, h=1.2, R=I3, emit=0.0, studs=True):
        """Brick with its bottom-centre at pos, w x d studs, studs on top."""
        pos = np.asarray(pos, float)
        self.boxp(pos + R @ np.array([0, h / 2, 0]), (w - 0.02, h, d - 0.02), col, R, emit)
        if studs:
            for i in range(int(w)):
                for j in range(int(d)):
                    self.stud(pos + R @ np.array([i - (w - 1) / 2, h, j - (d - 1) / 2]), col, R, emit=emit)
    def plate(self, pos, w, d, col, R=I3, emit=0.0, studs=True): self.brick(pos, w, d, col, 0.4, R, emit, studs)
    def glow(self, pos, r, col, a=1.0): self.lights.append((np.asarray(pos, float), r, col, a))


def fig(S, root, yaw=0.0, look=None, legL=0.0, legR=0.0, armL=0.0, armR=0.0, headY=0.0, scale=1.0, eye=0.0, emotion="stern", talk=0.0,
        blink=0.0, gaze=(0.0, 0.0), headX=0.0, tilt=0.0, mouth=None, handR=0.0):
    """Minifig-style toy figure (original): hinged legs, swinging arms, C-hands, cylinder head with a stud. ~4.6 units.
    Expressive printed face: round glossy eyes with catch-lights, blinking lids, gaze, brows by emotion
    (stern, fear, curious, determined, neutral, sleep), mouth (flat, smirk, open, grit) and head turn/nod/tilt."""
    L = dict(skin=(0.93, 0.76, 0.58), torso=(0.16, 0.17, 0.20), legs=(0.08, 0.08, 0.10), hair=None, collar=(0.10, 0.10, 0.12),
             print_=(0.65, 0.70, 0.75), scar=True, frost=True)
    if look: L.update(look)
    s = scale; root = np.asarray(root, float); Rb = Ry(yaw)
    def P(local): return root + Rb @ (np.asarray(local, float) * s)
    def B(joint, Rj, off, size, col, emit=0.0, cyl=False, Rl=None):
        c = P(np.asarray(joint) + Rj @ np.asarray(off)); Ro = Rb @ Rj if Rl is None else Rb @ Rj @ Rl
        (S.cylp if cyl else S.boxp)(c, np.asarray(size) * s, col, Ro, emit)
    for side, a in ((-1, legL), (1, legR)):  # legs hinge at the hip
        j = (side * 0.5, 1.75, 0); R = Rx(a)
        B(j, R, (0, -0.72, 0.02), (0.95, 1.45, 1.05), L["legs"]); B(j, R, (0, -1.6, 0.12), (0.95, 0.3, 1.3), L["legs"])
    B((0, 1.75, 0), I3, (0, 0.18, 0), (2.0, 0.36, 1.05), L["legs"])                     # hips
    B((0, 2.0, 0), I3, (0, 0.8, 0), (2.0, 1.6, 1.0), L["torso"])                         # torso
    B((0, 2.0, 0), I3, (0, 1.25, 0.505), (0.9, 0.5, 0.02), L["print_"])                  # printed chest plate
    B((0, 2.0, 0), I3, (0, 0.65, 0.505), (0.08, 1.1, 0.02), L["print_"])                 # zip line
    B((0, 2.0, 0), I3, (0, 1.68, 0.15), (2.1, 0.28, 0.75), L["collar"])                  # high collar
    for side, a in ((-1, armL), (1, armR)):  # arms swing at the shoulder, C-hands
        j = (side * 1.12, 3.35, 0); R = Rx(a) @ Rz(side * 0.12)
        B(j, R, (0, -0.6, 0), (0.6, 1.3, 0.68), L["torso"])
        Rhand = R @ Ry(handR if side > 0 else 0)
        B(j, Rhand, (0, -1.38, 0.08), (0.5, 0.42, 0.5), L["skin"], cyl=True)
        B(j, Rhand, (0, -1.45, 0.25), (0.22, 0.3, 0.3), (0.05, 0.05, 0.05))             # opening of the C
    B((0, 3.6, 0), I3, (0, 0.1, 0), (0.7, 0.22, 0.7), L["skin"], cyl=True)                # neck
    hj = (0, 3.72, 0); Rh = Ry(headY) @ Rx(headX) @ Rz(tilt)
    B(hj, Rh, (0, 0.55, 0), (1.25, 1.1, 1.25), L["skin"], cyl=True)                       # head
    B(hj, Rh, (0, 1.22, 0), (0.85, 0.3, 0.85), L["skin"], cyl=True)                       # stud
    if L["hair"] is not None: B(hj, Rh, (0, 1.07, -0.05), (1.32, 0.35, 1.32), L["hair"], cyl=True)
    dark = (0.03, 0.03, 0.04); white = (1, 1, 1); Rf = Rh @ Rx(1.5708)
    if emotion == "sleep": blink = 1.0
    gx, gy = gaze
    for side in (-1, 1):  # printed eyes
        ex, ey = side * 0.24, 0.66
        if blink >= 0.9:
            B(hj, Rh, (ex, ey - 0.02, 0.626), (0.19, 0.035, 0.02), dark)
        else:
            glow_eye = side > 0 and eye > 0
            col = (0.85, 0.97, 1.0) if glow_eye else dark
            B(hj, Rf, (ex + gx * 0.035, 0.622, -(ey + gy * 0.03)), (0.17, 0.02, 0.21), col, 2.2 * eye if glow_eye else 0.0, cyl=True)
            if not glow_eye: B(hj, Rf, (ex + 0.035 + gx * 0.035, 0.632, -(ey + 0.05 + gy * 0.03)), (0.05, 0.01, 0.05), white, 0.6, cyl=True)
            if blink > 0.05:
                h = 0.23 * blink
                B(hj, Rh, (ex, ey + 0.115 - h / 2, 0.634), (0.21, h, 0.01), L["skin"])
                B(hj, Rh, (ex, ey + 0.115 - h, 0.636), (0.21, 0.03, 0.01), dark)
    brow = {"stern": (0.35, 0.0, 0.0), "determined": (0.45, -0.03, 0.0), "fear": (-0.4, 0.06, 0.0), "curious": (0.0, 0.02, 0.09),
            "neutral": (0.0, 0.0, 0.0), "sleep": (0.0, -0.01, 0.0), "shock": (-0.15, 0.09, 0.0)}.get(emotion, (0.35, 0, 0))
    for side in (-1, 1):
        lift = brow[1] + (brow[2] if side > 0 else 0)
        B(hj, Rh, (side * 0.26, 0.88 + lift, 0.625), (0.30, 0.07, 0.02), dark, Rl=Rz(side * brow[0]))
    m = mouth or {"fear": "open", "shock": "open"}.get(emotion, "flat")
    if talk > 0.15 and m == "flat": m = "open"
    if m == "flat": B(hj, Rh, (0, 0.33, 0.625), (0.36, 0.05, 0.02), dark)
    elif m == "smirk": B(hj, Rh, (0.06, 0.35, 0.625), (0.34, 0.05, 0.02), dark, Rl=Rz(0.2))
    elif m == "open":
        o = 0.08 + 0.08 * max(talk, 0.5); B(hj, Rh, (0, 0.33, 0.624), (0.30, o, 0.02), dark); B(hj, Rh, (0, 0.33 + o / 2 - 0.02, 0.637), (0.24, 0.03, 0.01), white)
    elif m == "grit":
        B(hj, Rh, (0, 0.33, 0.624), (0.40, 0.12, 0.02), dark); B(hj, Rh, (0, 0.33, 0.637), (0.34, 0.07, 0.01), white)
        B(hj, Rh, (0, 0.33, 0.640), (0.01, 0.07, 0.01), dark)
    if L["scar"]: B(hj, Rh, (0.27, 0.80, 0.628), (0.05, 0.34, 0.02), (0.55, 0.28, 0.25), Rl=Rz(0.45))
    if eye > 0 and blink < 0.9:
        S.glow(P(np.asarray(hj) + Rh @ np.array([0.24, 0.66, 0.66])), 0.9 * s, (0.8, 0.97, 1.0), eye)
    if L["frost"]:
        for i, (x, z) in enumerate(((-0.8, 0.2), (-0.55, -0.2), (0.75, 0.1), (0.95, -0.25), (0.4, 0.3))):
            B((0, 3.6, 0), I3, (x, 0.03, z), (0.25, 0.1, 0.25), (0.9, 0.97, 1.0), 0.2, cyl=True)
    return P((0, 4.3, 0))


def alien(S, root, yaw=0.0, scale=1.45, legL=0.0, legR=0.0, armR=-1.2, armL=-1.2, rifle=True, light=1.0, seam=(0.3, 0.65, 1.0),
          visor=1.0, visor_h=1.0, headX=0.0, tilt=0.0, shoulder=(0.0, 0.0, 0.0), plate=None, headY=0.0):
    """Faceless alien trooper built from black bricks with translucent light strips. Expression lives in the visor
    (brightness, narrowing, flicker) and in posture (head nod/tilt, shoulder bob). plate = coloured shoulder plate (captain)."""
    s = scale; root = np.asarray(root, float); Rb = Ry(yaw); blk = (0.06, 0.065, 0.08)
    def P(local): return root + Rb @ (np.asarray(local, float) * s)
    def B(joint, Rj, off, size, col, emit=0.0, cyl=False):
        c = P(np.asarray(joint) + Rj @ np.asarray(off)); (S.cylp if cyl else S.boxp)(c, np.asarray(size) * s, col, Rb @ Rj, emit)
    for side, a in ((-1, legL), (1, legR)):
        j = (side * 0.5, 1.75, 0); R = Rx(a)
        B(j, R, (0, -0.8, 0), (0.85, 1.6, 0.95), blk); B(j, R, (0, -0.8, 0.48), (0.12, 1.2, 0.02), seam, 1.2)
    sh = np.array(shoulder)
    B((0, 2.0, 0), I3, (0, 0.9, 0) + sh, (2.1, 1.8, 1.05), blk)
    B((0, 2.0, 0), I3, (0, 0.9, 0.53) + sh, (0.12, 1.5, 0.02), seam, 1.3); B((0, 2.0, 0), I3, (0, 1.4, 0.53) + sh, (1.6, 0.1, 0.02), seam, 1.3)
    if plate is not None:
        for side in (-1, 1): B((0, 2.0, 0), Rz(side * -0.25), (side * 0.95, 1.75, 0) + sh, (0.9, 0.25, 1.15), plate)
    hj = np.array((0, 3.8, 0)) + sh; Rh = Ry(headY) @ Rx(headX) @ Rz(tilt)
    B(hj, Rh, (0, 0.7, 0), (1.0, 1.4, 1.0), blk)                    # tall faceless head
    B(hj, Rh, (0, 0.85, 0.51), (0.85, 0.12 * visor_h, 0.02), seam, 1.6 * visor)   # visor strip, no face
    B(hj, Rh, (0, 1.5, 0), (0.6, 0.2, 0.6), blk, cyl=True)          # stud
    if visor > 0.05: S.glow(P(hj + Rh @ np.array([0, 0.85, 0.6])), 0.7 * s, seam, 0.35 * visor)
    for side, a in ((-1, armL), (1, armR)):
        j = np.array((side * 1.2, 3.55, 0)) + sh; R = Rx(a)
        B(j, R, (0, -0.7, 0), (0.6, 1.5, 0.7), blk); B(j, R, (0, -1.55, 0.05), (0.5, 0.4, 0.5), blk, cyl=True)
    if rifle:
        c = P((0.3, 2.65, 1.1) + sh)
        S.boxp(c, np.array([0.35, 0.45, 2.6]) * s, (0.10, 0.10, 0.12), Rb)
        tip = P((0.3, 2.7, 2.45) + sh)
        if light > 0.02:
            S.boxp(tip, np.array([0.3, 0.3, 0.1]) * s, (0.85, 0.95, 1.0), Rb, 2.0 * light); S.glow(tip, 0.6 * s, (0.85, 0.95, 1.0), 0.7 * light)
            S.__dict__.setdefault('beams', []).append((tip, tip + Rb @ np.array([0, -0.12, 1.0]) * 16, 0.25, 4.5, (0.85, 0.95, 1.0), 0.16 * light))
    return P((0, 5.8, 0))


# ------------------------------------------------------------------ render
def render(S, eye, tgt, fov=40, key=(-0.4, 0.8, 0.45), keyc=(0.95, 0.98, 1.05), rim=(0.3, 0.2, -1.0), rimc=(0.25, 0.85, 1.0),
           amb=(0.10, 0.13, 0.17), fogc=(0.01, 0.025, 0.04), fogd=0.012, sky_top=(0.01, 0.02, 0.04), sky_bot=(0.0, 0.01, 0.02),
           stars=1.0, bright=1.0, shadow_c=(0, 0, 0), shadow_r=40.0, roll=0.0, near=0.2, far=600.0):
    eye = np.array(eye, float); key = np.array(key, float); key /= np.linalg.norm(key); rim = np.array(rim, float); rim /= np.linalg.norm(rim)
    BOX.set(S.box); CYL.set(S.cyl)
    lc = np.array(shadow_c, float)
    lvp = ortho(-shadow_r, shadow_r, -shadow_r, shadow_r, 1, 4 * shadow_r) @ lookat(lc + key * 2 * shadow_r, lc, up=(0, 0, 1) if abs(key[1]) > 0.99 else (0, 1, 0))
    sm_fbo.use(); sm_fbo.clear(depth=1.0); ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE)
    sprog["u_lvp"].write(gl(lvp))
    for d in (BOX, CYL):
        if d.n: d.svao.render(instances=d.n)
    V = lookat(eye, tgt, roll=roll); Pm = persp(fov, W / H, near, far); VP = Pm @ V
    ms_fbo.use(); ms_fbo.clear(0, 0, 0, 1)
    ctx.disable(moderngl.DEPTH_TEST)
    skyp["u_ivp"].write(gl(np.linalg.inv(VP))); skyp["u_eye"].value = tuple(eye); skyp["u_top"].value = sky_top; skyp["u_bot"].value = sky_bot
    skyp["u_stars"].value = stars; skyp["u_bright"].value = bright
    sky_vao.render(vertices=3)
    ctx.enable(moderngl.DEPTH_TEST)
    sm_tex.use(0); prog["u_sm"].value = 0
    for k_, v_ in (("u_vp", gl(VP)), ("u_lvp", gl(lvp))): prog[k_].write(v_)
    for k_, v_ in (("u_key", tuple(key)), ("u_keyc", keyc), ("u_rim", tuple(rim)), ("u_rimc", rimc), ("u_eye", tuple(eye)), ("u_fogc", fogc),
                   ("u_amb", amb), ("u_fogd", fogd), ("u_bright", bright)):
        prog[k_].value = v_
    for d in (BOX, CYL):
        if d.n: d.vao.render(instances=d.n)
    ctx.copy_framebuffer(rs_fbo, ms_fbo)
    img = np.frombuffer(rs_fbo.read(components=3), np.uint8).reshape(H, W, 3)[::-1].copy()
    # screen positions of light glows
    glows = []
    for p, r, col, a in S.lights:
        q = VP @ np.array([*p, 1.0])
        if q[3] <= 0.05: continue
        x, y = (q[0] / q[3] * 0.5 + 0.5) * W, (1 - (q[1] / q[3] * 0.5 + 0.5)) * H
        px = r * H / (2 * math.tan(math.radians(fov) / 2) * q[3])
        glows.append((x, y, px, col, a))
    return img, glows, VP


def post(img, focus_y=0.5, tilt=0.6, bloom=0.9, grade=None):
    """RGB uint8 -> bloom on bright bricks + tilt-shift blur away from focus_y (0..1 of height)."""
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = cv2.subtract(small, (150, 150, 150, 0))
    b1 = cv2.GaussianBlur(br, (0, 0), 6); b2 = cv2.GaussianBlur(br, (0, 0), 18)
    bl = cv2.resize(cv2.addWeighted(b1, 1.2, b2, 1.4, 0), (W, H), interpolation=cv2.INTER_LINEAR)
    out = cv2.addWeighted(img, 1.0, bl, bloom, 0)
    if grade is not None:
        lift, gamma, gain, sat = grade
        x = np.arange(256) / 255.0
        lut = np.clip((np.array(lift)[:, None] + (np.array(gain)[:, None] - np.array(lift)[:, None]) * x[None] ** (1 / np.array(gamma)[:, None])) * 255, 0, 255).astype(np.uint8)
        out = np.dstack([cv2.LUT(out[..., i], lut[i]) for i in range(3)])
        if sat != 1.0:
            hsv = cv2.cvtColor(out, cv2.COLOR_RGB2HSV); hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=sat); out = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    if tilt > 0:
        blur = cv2.resize(cv2.GaussianBlur(cv2.resize(out, (W // 3, H // 3)), (0, 0), 3.5), (W, H))
        y = np.abs(np.arange(H) / H - focus_y); m = np.clip((y - 0.16) / 0.25, 0, 1) * tilt
        m = np.repeat(m[:, None, None], 3, axis=2).astype(np.float32)
        out = (out.astype(np.float32) * (1 - m) + blur.astype(np.float32) * m).astype(np.uint8)
    return out
