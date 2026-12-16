"""Gravity Town: headless OpenGL (llvmpipe) low-poly render + cairo overlays -> one mp4 per shot -> _video.mp4.
usage: python3 render.py stills t1 t2 ...   |   python3 render.py   |   python3 render.py audio"""
import sys, os, json, math, subprocess, time
import numpy as np, cv2, cairocffi as cairo, moderngl
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import world as Wd
import v3kit as K

W, H, FPS = 1080, 1920, 30
K.init(HERE)
TM = json.load(open(f"{HERE}/timing.json")); LINES = TM["lines"]; TOTAL = round(TM["total"], 2)
def T(s): return next(l for l in LINES if l["scene"] == s)
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * k

SUN = np.array([0.55, 0.72, 0.42]); SUN /= np.linalg.norm(SUN)
SM = 4096

# ------------------------------------------------------------------ GL
ctx = moderngl.create_standalone_context(backend="egl")
VS = """#version 330
uniform mat4 u_vp; uniform mat4 u_lvp;
in vec3 in_pos; in vec3 in_nrm; in vec3 in_col;
in vec3 i_pos; in vec3 i_scl; in vec3 i_rot; in vec3 i_col; in float i_emit;
out vec3 v_w; out vec3 v_n; out vec3 v_c; out vec4 v_l; out float v_e;
mat3 rotm(vec3 r){ float cx=cos(r.x),sx=sin(r.x),cy=cos(r.y),sy=sin(r.y),cz=cos(r.z),sz=sin(r.z);
 mat3 Rx=mat3(1,0,0, 0,cx,sx, 0,-sx,cx); mat3 Ry=mat3(cy,0,-sy, 0,1,0, sy,0,cy); mat3 Rz=mat3(cz,sz,0, -sz,cz,0, 0,0,1);
 return Ry*Rx*Rz; }
void main(){ mat3 R=rotm(i_rot); vec3 w=R*(in_pos*i_scl)+i_pos; v_w=w; v_n=normalize(R*(in_nrm/i_scl));
 v_c=in_col*i_col; v_e=i_emit; v_l=u_lvp*vec4(w,1.0); gl_Position=u_vp*vec4(w,1.0); }"""
FS = """#version 330
uniform vec3 u_sun, u_eye, u_fogc, u_sky, u_gnd, u_tint; uniform float u_tintk, u_fogd, u_water, u_time, u_bright;
uniform sampler2DShadow u_sm; uniform vec2 u_res;
in vec3 v_w; in vec3 v_n; in vec3 v_c; in vec4 v_l; in float v_e; out vec4 f;
float shadow(){ vec3 p=v_l.xyz/v_l.w*0.5+0.5; if(p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0||p.z>1.0) return 1.0;
 float s=0.0; vec2 d=vec2(1.0/4096.0);
 for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++) s+=texture(u_sm, vec3(p.xy+vec2(i,j)*d*1.3, p.z-0.0009));
 return s/9.0; }
vec3 post(vec3 c){ c=mix(c, c*u_tint, u_tintk); float l=dot(c,vec3(0.3,0.59,0.11)); c=mix(vec3(l),c,1.12)*u_bright;
 vec2 uv=gl_FragCoord.xy/u_res; float v=length((uv-0.5)*vec2(0.8,1.0)); c*=mix(1.0,0.62,smoothstep(0.35,0.85,v)); return c; }
void main(){ vec3 V=normalize(u_eye-v_w); vec3 n=normalize(v_n); if(dot(n,V)<0.0) n=-n;
 vec3 base=v_c; float sh=shadow(); float dist=length(u_eye-v_w);
 if(u_water>0.5){ n=normalize(vec3(0.06*sin(v_w.x*0.6+u_time*1.7)+0.04*sin(v_w.z*0.9-u_time*1.3),1.0,0.06*cos(v_w.z*0.5+u_time*1.5)));
   float fr=pow(1.0-max(dot(n,V),0.0),3.0); vec3 refl=mix(u_fogc,u_sky,0.5);
   vec3 c=mix(base*(0.55+0.45*sh),refl,0.25+0.6*fr); vec3 h=normalize(V+u_sun); c+=vec3(1.0,0.95,0.8)*pow(max(dot(n,h),0.0),180.0)*1.4*sh;
   c=mix(c,u_fogc,1.0-exp(-dist*u_fogd)); f=vec4(post(c),1.0); return; }
 float dif=max(dot(n,u_sun),0.0)*sh; vec3 amb=mix(u_gnd,u_sky,n.y*0.5+0.5);
 vec3 c=base*(amb*0.62+dif*vec3(1.0,0.95,0.84)*0.78)+base*v_e;
 c=mix(c,u_fogc,1.0-exp(-dist*u_fogd)); f=vec4(post(c),1.0); }"""
SVS = """#version 330
uniform mat4 u_lvp; in vec3 in_pos; in vec3 i_pos; in vec3 i_scl; in vec3 i_rot;
mat3 rotm(vec3 r){ float cx=cos(r.x),sx=sin(r.x),cy=cos(r.y),sy=sin(r.y),cz=cos(r.z),sz=sin(r.z);
 mat3 Rx=mat3(1,0,0, 0,cx,sx, 0,-sx,cx); mat3 Ry=mat3(cy,0,-sy, 0,1,0, sy,0,cy); mat3 Rz=mat3(cz,sz,0, -sz,cz,0, 0,0,1);
 return Ry*Rx*Rz; }
void main(){ vec3 w=rotm(i_rot)*(in_pos*i_scl)+i_pos; gl_Position=u_lvp*vec4(w,1.0); }"""
SFS = "#version 330\nvoid main(){}"
SKYV = "#version 330\nin vec2 p; out vec2 q; void main(){ q=p; gl_Position=vec4(p,0.9999,1.0); }"
SKYF = """#version 330
uniform mat4 u_ivp; uniform vec3 u_eye, u_sun, u_sky, u_fogc, u_tint; uniform float u_tintk, u_bright; uniform vec2 u_res;
in vec2 q; out vec4 f;
void main(){ vec4 a=u_ivp*vec4(q,1.0,1.0); vec3 d=normalize(a.xyz/a.w-u_eye);
 float h=clamp(d.y,0.0,1.0); vec3 c=mix(u_fogc,u_sky,pow(h,0.55));
 float s=max(dot(d,u_sun),0.0); c+=vec3(1.0,0.92,0.7)*(pow(s,900.0)*2.5+pow(s,24.0)*0.25);
 c=mix(c, c*u_tint, u_tintk); float l=dot(c,vec3(0.3,0.59,0.11)); c=mix(vec3(l),c,1.12)*u_bright;
 vec2 uv=gl_FragCoord.xy/u_res; float v=length((uv-0.5)*vec2(0.8,1.0)); c*=mix(1.0,0.62,smoothstep(0.35,0.85,v)); f=vec4(c,1.0); }"""
VSM = VS.replace("in vec3 i_pos; in vec3 i_scl; in vec3 i_rot; in vec3 i_col; in float i_emit;", "in vec3 i_pos; in vec3 i_scl; in vec3 i_c0; in vec3 i_c1; in vec3 i_c2; in vec3 i_col; in float i_emit;").replace("mat3 R=rotm(i_rot);", "mat3 R=mat3(i_c0,i_c1,i_c2);")
SVSM = SVS.replace("in vec3 i_rot;", "in vec3 i_c0; in vec3 i_c1; in vec3 i_c2;").replace("rotm(i_rot)", "mat3(i_c0,i_c1,i_c2)")
prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
progm = ctx.program(vertex_shader=VSM, fragment_shader=FS)
sprogm = ctx.program(vertex_shader=SVSM, fragment_shader=SFS)
sprog = ctx.program(vertex_shader=SVS, fragment_shader=SFS)
skyp = ctx.program(vertex_shader=SKYV, fragment_shader=SKYF)

t0 = time.time()
STATIC, LAKE, DYN, CROWD = Wd.build()
import rig as RG
IDENT = np.array([[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 0]], np.float32)


class Draw:
    def __init__(self, mesh_arr, inst, water=False):
        self.vbo = ctx.buffer(mesh_arr.tobytes()); self.n_inst = len(inst)
        self.ibo = ctx.buffer(reserve=max(1, len(inst)) * 52, dynamic=True); self.ibo.write(inst.tobytes())
        self.vao = ctx.vertex_array(prog, [(self.vbo, "3f 3f 3f", "in_pos", "in_nrm", "in_col"),
                                           (self.ibo, "3f 3f 3f 3f 1f/i", "i_pos", "i_scl", "i_rot", "i_col", "i_emit")])
        self.svao = ctx.vertex_array(sprog, [(self.vbo, "3f 24x", "in_pos"), (self.ibo, "3f 3f 3f 16x/i", "i_pos", "i_scl", "i_rot")])
        self.water = water
    def update(self, inst): self.ibo.write(inst.astype(np.float32).tobytes()); self.n_inst = len(inst)


static_d = Draw(STATIC.arrays(), IDENT)
lake_d = Draw(LAKE.arrays(), IDENT, water=True)
dyn_d = {k: Draw(d.base.arrays(), d.pose({0: -1, 1: -1, 2: -1, 3: -1, 4: -1})) for k, d in DYN.items()}


class PartsDraw:
    def __init__(self, base_arr, cap=8000):
        self.vbo = ctx.buffer(base_arr.tobytes()); self.ibo = ctx.buffer(reserve=cap * 76, dynamic=True); self.n_inst = 0
        self.vao = ctx.vertex_array(progm, [(self.vbo, "3f 3f 3f", "in_pos", "in_nrm", "in_col"),
                                            (self.ibo, "3f 3f 3f 3f 3f 3f 1f/i", "i_pos", "i_scl", "i_c0", "i_c1", "i_c2", "i_col", "i_emit")])
        self.svao = ctx.vertex_array(sprogm, [(self.vbo, "3f 24x", "in_pos"), (self.ibo, "3f 3f 3f 3f 3f 16x/i", "i_pos", "i_scl", "i_c0", "i_c1", "i_c2")])
    def update(self, arr):
        self.n_inst = len(arr)
        if len(arr): self.ibo.write(arr.astype(np.float32).tobytes())


parts_d = PartsDraw(Wd.base_cube().arrays())
print("world built", round(time.time() - t0, 1), "s; static tris", len(STATIC.arrays()) // 3)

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


def look(eye, tgt, up=(0, 1, 0), roll=0.0):
    eye, tgt = np.array(eye, float), np.array(tgt, float)
    f = tgt - eye; f /= np.linalg.norm(f); s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    if roll: s, u = s * math.cos(roll) + u * math.sin(roll), u * math.cos(roll) - s * math.sin(roll)
    M = np.eye(4); M[0, :3], M[1, :3], M[2, :3] = s, u, -f; M[:3, 3] = -M[:3, :3] @ eye
    return M


def gl(m): return m.T.astype("f4").tobytes()


# ------------------------------------------------------------------ shots
L_ = {l["scene"]: l for l in LINES}
SIREN0 = L_["siren"]["start"] + 1.6     # "the siren rings"
TAU_OFF = L_["lift"]["start"] + 0.6     # "...it happens!"
TAU_BACK = L_["fall"]["start"] + 1.25   # "everything comes crashing"
GAP = TAU_OFF - SIREN0
HW_T = L_["float"]["start"] + 2.9       # "even my homework"
HERO_SPOT = np.array([-6.95, 0.0, 20.0])


def keys(t, ks):
    if t <= ks[0][0]: return np.array(ks[0][1], float), np.array(ks[0][2], float)
    for (ta, ea, ga), (tb, eb, gb) in zip(ks, ks[1:]):
        if t <= tb:
            k = sm((t - ta) / (tb - ta)); return vlerp(ea, eb, k), vlerp(ga, gb, k)
    return np.array(ks[-1][1], float), np.array(ks[-1][2], float)


def B(name): return [s for s in SHOTS if s["name"] == name][0]


SHOTS = [
    dict(name="hook", t0=0.0, t1=5.08, w=lambda t: GAP + 2.8 + t, fov=56,
         cam=lambda t: keys(t, [(0, (-1.4, 2.5, 22.0), (-6.6, 2.3, 20.0)), (5.08, (-1.8, 3.3, 23.8), (-6.8, 2.6, 19.8))]), focus=(-6, 0, 18)),
    dict(name="intro", t0=5.08, t1=7.22, w=lambda t: -25 + t, fov=44,
         cam=lambda t: keys(t, [(5.08, (-1.2, 1.9, 22.6), (-3.0, 1.75, 17.5)), (7.22, (-1.5, 1.8, 21.2), (-3.0, 1.75, 17.5))]), focus=(-3, 0, 14)),
    dict(name="siren_a", t0=7.22, t1=9.05, w=lambda t: t - SIREN0, fov=50,
         cam=lambda t: keys(t, [(7.22, (7, 19.5, 32), (0, 23.5, 3)), (9.05, (3, 23, 15), (0, 24, 3))]), focus=(0, 0, 10)),
    dict(name="siren_b", t0=9.05, t1=11.5, w=lambda t: t - SIREN0, fov=56,
         cam=lambda t: keys(t, [(9.05, (5.5, 6.8, 37), (-4, 0.8, 21)), (11.5, (3.0, 4.6, 31), (-5.5, 1.0, 19))]), focus=(-2, 0, 22)),
    dict(name="chains", t0=11.5, t1=13.2, w=lambda t: t - SIREN0, fov=46,
         cam=lambda t: keys(t, [(11.5, (-4.6, 3.4, 35.5), (2.0, 0.5, 25.6)), (13.2, (-5.2, 2.8, 32.0), (2.0, 0.4, 25.6))]), focus=(2, 0, 26)),
    dict(name="cows", t0=13.2, t1=14.85, w=lambda t: t - SIREN0, fov=54,
         cam=lambda t: keys(t, [(13.2, (-65.5, 2.2, 27.5), (-70.5, 1.1, 22)), (14.85, (-65, 2.8, 26), (-72, 1.1, 20.5))]), focus=(-72, 0, 22)),
    dict(name="lift", t0=14.85, t1=16.15, w=lambda t: t - SIREN0, fov=46,
         cam=lambda t: keys(t, [(14.85, (-3.9, 2.0, 22.4), (-6.6, 1.8, 20.0)), (16.15, (-3.6, 2.9, 22.6), (-6.8, 2.6, 20.0))]), focus=(-6, 0, 18)),
    dict(name="float_lake", t0=16.15, t1=17.9, w=lambda t: t - SIREN0, fov=60,
         cam=lambda t: keys(t, [(16.15, (40, 2.5, 16), (66, 3, -8)), (17.9, (42, 11, 20), (66, 10, -8))]), focus=(62, 0, -6)),
    dict(name="float_hero", t0=17.9, t1=20.6, w=lambda t: t - SIREN0, fov=56,
         cam=lambda t: keys(t, [(17.9, (-2.8, 3.0, 25.5), (-7.6, 2.6, 20.0)), (20.6, (-2.3, 4.4, 26.8), (-7.8, 3.9, 19.6))]), focus=(-6, 0, 18)),
    dict(name="fall", t0=20.6, t1=23.7, w=lambda t: t - SIREN0, fov=58,
         cam=lambda t: keys(t, [(20.6, (3, 10, 33), (-5, 3.5, 18)), (23.7, (0.5, 5.0, 28.5), (-6.5, 1.2, 19))]), focus=(-4, 0, 18)),
    dict(name="science", t0=23.7, t1=27.05, w=lambda t: GAP + t - 24.0, fov=60,
         cam=lambda t: (np.array([36.6, 1.9, 18.0]) + np.array([0, 1.0, 2.0]) * sm((t - 23.7) / 3.3),
                        np.array([34.4, 1.8, 7.5]) + np.array([0.3, 1, -0.6]) * machine_lift(t - MACH_T) * 0.95), focus=(34, 0, 8)),
    dict(name="twist", t0=27.05, t1=31.45, w=lambda t: -70 + t, fov=58,
         cam=lambda t: keys(t, [(27.05, (0.6, 1.5, 40.5), (0, 5.5, 20)), (29.4, (0.5, 1.6, 38.0), (0, 6.5, 20)), (31.45, (0.3, 1.8, 37.4), (0, 5.2, 22))]), focus=(0, 0, 25)),
    dict(name="end", t0=31.45, t1=TOTAL, w=lambda t: -70 + t, fov=60,
         cam=lambda t: keys(t, [(31.45, (25, 60, 110), (0, 4, -5)), (TOTAL, (35, 95, 165), (0, 0, -10))]), focus=(0, 0, 10)),
]
MACH_T = L_["science"]["start"] + 1.3


def cur_shot(t):
    for s in SHOTS:
        if s["t0"] <= t < s["t1"]: return s
    return SHOTS[-1]


def machine_lift(tau):
    if tau <= 0: return 0.0
    return 2.5 * tau + 1.6 * tau * tau


def clock_time(t):
    s = cur_shot(t)["name"]
    if s == "siren_a": return 58.75 + 0.25 * sm((t - 7.22) / 1.8)
    if s == "twist": return 59.62 + 0.33 * (t - 27.05) / 4.4
    if s in ("hook", "lift", "float_lake", "float_hero", "fall", "science"): return 60.0 + max(0, cur_shot(t)["w"](t) - GAP) / 60
    return 59.0 if s in ("siren_b", "chains", "cows") else 40.0


def shake(t):
    a = 0.0
    for (tc, amp, d) in ((TAU_OFF, 0.12, 0.5), (TAU_BACK + 1.0, 0.4, 0.9), (TAU_BACK + 1.5, 0.25, 0.6)):
        if tc <= t < tc + d: a += amp * (1 - (t - tc) / d)
    return np.array([math.sin(t * 61), math.sin(t * 47 + 1), math.sin(t * 53 + 2)]) * a


def float_k(tau):
    if tau <= 0: return 0.0
    if tau < 10: return sm(tau / 0.9)
    return 1 - sm((tau - 10) / 0.4)


def env(t):
    i = int(t * FPS)
    return float(np.clip(K.ENV[i] * 1.2, 0, 1)) if 0 <= i < len(K.ENV) else 0.0


def blink(t, seed=0.0):
    x = (t + seed) % 3.3
    return 1.0 if x < 0.11 else 0.0


SCIENTISTS = [dict(stand=(32.6, 10.75), yaw=0.0, look=dict(skin=(0.98, 0.80, 0.62), shirt=(0.97, 0.97, 0.97), stripe=(0.3, 0.5, 0.9), pants=(0.25, 0.25, 0.3),
                   shoes=(0.15, 0.15, 0.18), hair=(0.55, 0.55, 0.58), style="short", hat=None, blush=False), s=1.0, seed=1.0),
              dict(stand=(34.2, 10.75), yaw=0.0, look=dict(skin=(0.62, 0.42, 0.28), shirt=(0.97, 0.97, 0.97), stripe=(0.3, 0.5, 0.9), pants=(0.2, 0.2, 0.3),
                   shoes=(0.15, 0.15, 0.18), hair=(0.10, 0.08, 0.06), style="bob", hat=None, blush=False), s=0.95, seed=2.3)]


def crowd_parts(P, w, t, near):
    tau = w - GAP
    for i, c in enumerate(CROWD):
        sx, sz = c["stand"]; stand = np.array([sx, 0.0, sz])
        if np.linalg.norm(stand - near) > 75 or np.linalg.norm(stand - HERO_SPOT) < 4.6: continue
        n = np.array([math.sin(c["yaw"]), 0, math.cos(c["yaw"])])  # facing the rail
        u = np.array(c["u"], float)
        Q = stand - n * 2.4 - u * c["L"]
        look = c["look"] if not (tau > 0 and c["hat"] >= 0) else dict(c["look"], hat=None)
        if w < c["delay"]:
            d = c["speed"] * (c["delay"] - w); per = 18.0
            m = d % (2 * per); off = m if m < per else 2 * per - m; back = m < per
            pos = Q - u * off; dirv = -u if back else u
            yaw = math.atan2(dirv[0], dirv[2]); ph = c["ph"] + d * 3.2
            RG.character(P, pos, yaw, look, RG.walk_pose(ph), dict(emotion="neutral", blink=blink(t, c["seed"])), c["s"], detail=False)
            continue
        T = np.linalg.norm(stand - Q) / 4.2
        k = (w - c["delay"]) / T
        if k < 1:
            pos = Q + (stand - Q) * k; dv = stand - Q
            RG.character(P, pos, math.atan2(dv[0], dv[2]), look, RG.walk_pose(c["ph"] + (w - c["delay"]) * 11, run=True),
                         dict(emotion="shock"), c["s"], detail=False)
            continue
        fk = float_k(tau)
        RG.character(P, stand, c["yaw"], look, RG.hold_pose(fk, t, c["seed"]), dict(emotion="shock" if fk > 0.2 else "neutral", blink=blink(t, c["seed"])), c["s"], detail=False)


def hero_parts(P, t, s, w):
    name = s["name"]; tau = w - GAP; m = env(t); b = blink(t)
    H = RG.HERO
    if name in ("hook", "lift", "float_hero", "fall", "chains", "cows", "float_lake", "siren_b"):
        if name == "siren_b":
            k = (w - 0.25) / 2.3
            if k < 1:
                Q = np.array([-1.5, 0, 29.0]); pos = Q + (HERO_SPOT - Q) * max(k, 0); dv = HERO_SPOT - Q
                pose = RG.walk_pose(max(w, 0) * 11, run=True) if k > 0 else {}
                return RG.character(P, pos, math.atan2(dv[0], dv[2]), H, pose, dict(emotion="shock", mouth=m, blink=b))
        fk = float_k(tau)
        emo = "smile" if fk < 0.2 else "laugh"
        if name == "lift": emo = "neutral" if tau < 0 else "shock"
        if name == "float_hero" and t > HW_T: emo = "shock"
        if name == "fall" and tau > 10.4: emo = "dizzy"
        if name == "hook": emo = "laugh"
        return RG.character(P, HERO_SPOT, math.pi / 2, H, RG.hold_pose(fk, t, 0.4), dict(emotion=emo, mouth=m, blink=b))
    if name == "intro":
        pos = np.array([-3.0, 0.16, 17.5]); cam = np.array([-1.3, 0, 22.0]); dv = cam - pos
        pose = dict(armRz=2.55 + 0.35 * math.sin(t * 10), armR=-0.2, armL=0.1 * math.sin(t * 2), headY=0.1 * math.sin(t * 1.7), bob=0.02 * math.sin(t * 6))
        return RG.character(P, pos, math.atan2(dv[0], dv[2]), H, pose, dict(emotion="smile", mouth=m, blink=b))
    if name == "twist":
        stop = L_["twist"]["start"] + 1.9
        z = 28.5 + 1.25 * (min(t, stop) - 27.05)
        pos = np.array([0.2, 0.0, z])
        if t < stop:
            pose = RG.walk_pose((t - 27.05) * 1.25 * 3.2)
            return RG.character(P, pos, 0.0, H, pose, dict(emotion="smile", mouth=m, blink=b))
        k = sm((t - stop) / 0.5)
        pose = dict(headY=0.55 * math.sin((t - stop) * 3.0) * k, headP=-0.25 * k, armL=-0.5 * k, armR=-0.5 * k, armLz=0.4 * k, armRz=0.4 * k)
        return RG.character(P, pos, 0.0, H, pose, dict(emotion="scared", mouth=m, blink=b))
    return None


def render3d(t):
    s = cur_shot(t)
    eye, tgt = s["cam"](t); eye = eye + shake(t)
    w = s["w"](t); tau = w - GAP
    taus = {0: tau, 1: (t - MACH_T) if s["name"] == "science" else -1, 2: -1, 3: -1,
            4: (t - HW_T) if s["name"] == "float_hero" else (tau - (HW_T - TAU_OFF) if s["name"] == "fall" else -1)}
    for k, d in DYN.items():
        inst = d.pose(taus)
        if k == "machine":
            mt = taus[1]; ml = machine_lift(mt)
            inst[0, 1] = Wd.MACHINE[1] + ml; inst[0, 0] = Wd.MACHINE[0] + 0.3 * ml; inst[0, 2] = Wd.MACHINE[2] - 0.6 * ml
            inst[0, 6:9] = np.array([0.0, 0.4, 0.0]) + np.array([0.25, 0.15, 0.35]) * max(mt, 0)
        if k == "hands":
            mm = clock_time(t); hr = (11 + mm / 60) % 12
            inst[0, 8] = -2 * math.pi * hr / 12; inst[1, 8] = -2 * math.pi * (mm % 60) / 60
        if k == "light":
            on = 0 <= w < GAP; bl = 0.5 + 0.5 * math.sin(t * 14)
            inst[0, 12] = (1.6 * bl + 0.3) if on else 0.0
        if k == "hat":
            inst[:, 3:6] *= (1.0 if tau > 0 else 0.0)
        if k == "homework" and taus[4] <= 0:
            inst[:, 3:6] = 0
        dyn_d[k].update(inst)
    P = RG.Parts()
    crowd_parts(P, w, t, np.array(s["focus"], float))
    hero_parts(P, t, s, w)
    for c in SCIENTISTS:
        sx, sz = c["stand"]; fk = float_k(tau) if s["name"] == "science" else 0.0
        pose = RG.hold_pose(fk, t, c["seed"])
        if s["name"] == "science" and t > MACH_T + 0.3:  # one hand lets go, reaching for the machine
            pose.update(armR=-2.6 + 0.3 * math.sin(t * 7), armRz=0.3)
        RG.character(P, (sx, 0, sz), c["yaw"], c["look"], pose, dict(emotion="shock" if fk > 0.2 else "neutral", blink=blink(t, c["seed"])), c["s"], detail=False)
    parts_d.update(P.array())
    tint = (1.0, 1.0, 1.0); tk = 0.0; bright = 1.0
    if s["name"] == "twist":
        k2 = sm((t - (L_["twist"]["start"] + 1.4)) / 1.5)
        tint, tk, bright = (1.35, 0.55, 0.55), 0.6 * k2, 1.0 - 0.18 * k2
    if s["name"] == "end": tint, tk, bright = (0.8, 0.8, 1.15), 0.3 * sm((t - 31.45) / 2.0), 1.0 - 0.15 * sm((t - 31.45) / 2.0)
    f = np.array(s["focus"], float); R = 95
    lv = look(f + SUN * 260, f)
    lvp = ortho(-R, R, -R, R, 10, 560) @ lv
    sm_fbo.use(); sm_fbo.clear(depth=1.0); ctx.enable(moderngl.DEPTH_TEST)
    sprog["u_lvp"].write(gl(lvp)); sprogm["u_lvp"].write(gl(lvp))
    for d in [static_d] + list(dyn_d.values()) + [parts_d]:
        if d.n_inst: d.svao.render(instances=d.n_inst)
    ms_fbo.use(); ctx.viewport = (0, 0, W, H)
    sky_c = np.array([0.36, 0.62, 0.98]); fog_c = np.array([0.80, 0.89, 1.0])
    vp = persp(s["fov"], W / H, 0.15, 900) @ look(eye, tgt)
    ms_fbo.clear(*fog_c, 1.0, depth=1.0)
    ctx.disable(moderngl.DEPTH_TEST)
    skyp["u_ivp"].write(gl(np.linalg.inv(vp)))
    for n_, v in (("u_eye", eye), ("u_sun", SUN), ("u_sky", sky_c), ("u_fogc", fog_c), ("u_tint", tint)): skyp[n_].value = tuple(map(float, v))
    skyp["u_tintk"].value = tk; skyp["u_bright"].value = bright; skyp["u_res"].value = (W, H)
    sky_vao.render()
    ctx.enable(moderngl.DEPTH_TEST)
    sm_tex.use(0)
    for pr in (prog, progm):
        pr["u_sm"].value = 0; pr["u_vp"].write(gl(vp)); pr["u_lvp"].write(gl(lvp))
        for n_, v in (("u_eye", eye), ("u_sun", SUN), ("u_sky", sky_c * 1.05), ("u_gnd", (0.45, 0.48, 0.35)), ("u_fogc", fog_c), ("u_tint", tint)):
            pr[n_].value = tuple(map(float, v))
        pr["u_tintk"].value = tk; pr["u_bright"].value = bright; pr["u_fogd"].value = 0.0021; pr["u_time"].value = t; pr["u_res"].value = (W, H)
        pr["u_water"].value = 0.0
    for d in [static_d] + list(dyn_d.values()) + [lake_d]:
        prog["u_water"].value = 1.0 if d.water else 0.0
        if d.n_inst: d.vao.render(instances=d.n_inst)
    if parts_d.n_inst: parts_d.vao.render(instances=parts_d.n_inst)
    ctx.copy_framebuffer(rs_fbo, ms_fbo)
    img = np.frombuffer(rs_fbo.read(components=4), np.uint8).reshape(H, W, 4)[::-1]
    return cv2.cvtColor(img, cv2.COLOR_RGBA2BGRA), vp, s


# ------------------------------------------------------------------ overlays
YEL = (1.0, 0.90, 0.10); OUT = (0.10, 0.06, 0.02)


def project(vp, p):
    q = vp @ np.array([*p, 1.0])
    if q[3] <= 0: return None
    q = q[:3] / q[3]; return (q[0] * 0.5 + 0.5) * W, (1 - (q[1] * 0.5 + 0.5)) * H


def caption_groups(line):
    words = line["text"].split(); groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 2 or w[-1] in ".,?!" or w.endswith("..."): groups.append(cur); cur = []
    if cur: groups.append(cur)
    lens = [sum(len(w) + 2 for w in g) for g in groups]; tot = sum(lens); acc = 0; out = []
    for g, n in zip(groups, lens):
        a = line["start"] + (line["end"] - line["start"]) * acc / tot; acc += n
        out.append((" ".join(g), a, line["start"] + (line["end"] - line["start"]) * acc / tot))
    return out


NUMS = {"12...", "10", "11:59,", "OFF", "WHOOSH!"}
RED_W = {"didn't", "ring...", "siren", "street."}


def captions(c, t):
    for l in LINES:
        g = caption_groups(l)
        for j, (txt, a, b) in enumerate(g):
            nxt = g[j + 1][1] if j + 1 < len(g) else b + 0.25
            if a <= t < nxt:
                big = any(w in NUMS for w in txt.split())
                size = 150 if big else 118
                col = YEL
                if l["scene"] == "twist" and any(w.lower() in RED_W for w in txt.split()): col = (1.0, 0.28, 0.25)
                c.select_font_face("Lilita One", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
                tw = c.text_extents(txt)[4]; sc = min(1.0, 980 / max(tw, 1))
                pop = (1 + 0.22 * (1 - sm((t - a) / 0.11))) * sc
                c.save(); c.translate(W / 2, 1430); c.scale(pop, pop)
                K.ftext(c, txt, 0, 0, size, fill=col, stroke=OUT, sw=22, shadow=True)
                c.restore()


def pill(c, x, y, txt, col=(1, 1, 1), bg=(0.05, 0.05, 0.1, 0.7), size=64):
    c.select_font_face("Lilita One", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    tw = c.text_extents(txt)[4]; K.rrect(c, x - tw / 2 - 34, y - size * 0.75, tw + 68, size * 1.5, size * 0.75)
    c.set_source_rgba(*bg); c.fill(); K.ftext(c, txt, x, y, size, fill=col, stroke=(0, 0, 0), sw=8, shadow=False)


def overlays(c, t, vp, s):
    name = s["name"]
    # siren rings
    w = s["w"](t)
    if 0 <= w < GAP and name in ("siren_b", "chains"):
        p = project(vp, Wd.SIREN)
        if p:
            for k in range(3):
                ph = ((t * 1.6) + k / 3) % 1
                c.set_source_rgba(1, 0.2, 0.15, 0.7 * (1 - ph)); c.set_line_width(10); c.arc(p[0], p[1], 30 + ph * 260, 0, 7); c.stroke()
        c.set_source_rgba(1, 0.1, 0.05, 0.10 * (0.5 + 0.5 * math.sin(t * 14))); c.paint()
    # digital clock pill
    if name in ("siren_a", "twist"):
        m = clock_time(t); sec = int((m % 1) * 60)
        txt = f"11:59:{sec:02d}" if m < 60 else "12:00"
        pill(c, W / 2, 330, txt, col=(1, 0.35, 0.3) if name == "twist" else (1, 1, 1), size=74)
    if name == "hook" and t < 1.8:
        pill(c, W / 2, 330, "12:00", col=YEL, size=80)
    if name == "hook" and 1.8 <= t:
        pill(c, W / 2, 330, f"GRAVITY OFF  {math.ceil(10 - (s['w'](t) - GAP))}s", col=(0.55, 0.95, 1.0), size=66)
    # big countdown during float
    if name in ("float_lake", "float_hero", "fall", "lift"):
        tau = s["w"](t) - GAP
        if 0 < tau < 10:
            left = math.ceil(10 - tau); pill(c, W / 2, 330, f"GRAVITY OFF  {left}s", col=(0.55, 0.95, 1.0), size=66)
        elif 10 <= tau < 11.4:
            pill(c, W / 2, 330, "GRAVITY ON!", col=(1, 0.4, 0.3), size=70)
    # hook title
    if name == "intro": K.title(c, t, "WELCOME TO", "GRAVITY TOWN", 5.6, 7.22, y=420, col2=YEL, stroke=(0.08, 0.10, 0.35), size=(96, 124))
    # flashes on hard beats
    for tc in (TAU_OFF, TAU_BACK, 27.05):
        if tc <= t < tc + 0.16: c.set_source_rgba(1, 1, 1, 0.8 * (1 - (t - tc) / 0.16)); c.paint()
    if name == "end":
        p = (t - 31.45) / (TOTAL - 31.45)
        c.set_source_rgba(0.05, 0.03, 0.15, 0.35 * sm(p * 3)); c.paint()
        k = sm((p - 0.05) * 5)
        c.save(); c.translate(W / 2, 640); sc = 0.6 + 0.4 * k + 0.03 * math.sin(t * 5); c.scale(sc, sc); c.rotate(-0.04)
        K.ftext(c, "PART 2", 0, -75, 150, font="Luckiest Guy", fill=YEL, stroke=(0.80, 0.08, 0.35), sw=20, a=k)
        K.ftext(c, "TOMORROW!", 0, 85, 118, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.80, 0.08, 0.35), sw=18, a=k); c.restore()
        K.ftext(c, "Follow so you don't miss it", W / 2, 1560, 56, a=sm((p - 0.35) * 5))
    # brand
    K.ftext(c, "BEYOND FICTION TV", W / 2, 120, 40, fill=(1, 1, 1), stroke=(0.05, 0.05, 0.1), sw=8, shadow=False, a=0.9)
    if name != "end": captions(c, t)


def frame(t):
    img, vp, s = render3d(t)
    img = np.ascontiguousarray(img)
    surf = cairo.ImageSurface.create_for_data(memoryview(img.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); overlays(c, t, vp, s); surf.flush()
    return img


def stills(ts):
    tiles = []
    for t in ts:
        a = time.time(); img = frame(t); print(f"t={t} {time.time() - a:.2f}s")
        tiles.append(cv2.resize(img[:, :, :3], (360, 640), interpolation=cv2.INTER_AREA))
        cv2.imwrite(f"{HERE}/_still_{t:05.2f}.jpg", img[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 90])
    rows = [np.hstack(tiles[i:i + 5] + [np.zeros_like(tiles[0])] * (5 - len(tiles[i:i + 5]))) for i in range(0, len(tiles), 5)]
    cv2.imwrite(f"{HERE}/stills.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


def video():
    os.makedirs(f"{HERE}/_shots", exist_ok=True); parts = []
    for i, s in enumerate(SHOTS):
        f0, f1 = round(s["t0"] * FPS), round(s["t1"] * FPS)
        out = f"{HERE}/_shots/{i:02d}_{s['name']}.mp4"; tmp = out[:-4] + ".tmp.mp4"; parts.append(out)
        if os.path.exists(out): continue
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        a = time.time()
        for fi in range(f0, f1): p.stdin.write(frame(fi / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(tmp, out)
        print(s["name"], f1 - f0, "frames", round(time.time() - a, 1), "s", flush=True)
    with open(f"{HERE}/_shots/list.txt", "w") as fh:
        for pth in parts: fh.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{HERE}/_shots/list.txt", "-c", "copy", f"{HERE}/_video.mp4"], check=True)
    print("video done")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        stills([float(x) for x in sys.argv[2:]] or [1.0, 4.0, 6.3, 8.0, 10.0, 12.0, 14.0, 15.9, 17.0, 19.6, 21.5, 23.0, 26.0, 28.0, 30.5])
    else:
        video()
