// KLOUDRAY V2.22 core: path tracer with texture maps, orthographic camera and guide layers for the style plugins.
// New in 2.1: rounded edges, light passing through clay and porcelain, glass, clear coat, settled snow, edge wear, grime.
// All of those are off unless asked for, and then the picture is the same as V1 and V2 would give.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <thread>
#include <atomic>
#include <cstring>
#include <string>
#include <cstdint>
using namespace std;
struct V {
  float x, y, z;
  V(float a = 0) : x(a), y(a), z(a) {}
  V(float a, float b, float c) : x(a), y(b), z(c) {}
};
static inline V operator+(V a, V b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V operator-(V a, V b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V operator*(V a, V b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline V operator*(V a, float b) { return V(a.x * b, a.y * b, a.z * b); }
static inline V operator/(V a, float b) { return a * (1.f / b); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cross(V a, V b) {
  return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
}
static inline float len(V a) { return sqrtf(dot(a, a)); }
static inline V norm(V a) {
  float l = len(a);
  return l > 1e-20f ? a / l : V(0, 1, 0);
}
static inline V mix(V a, V b, float t) { return a * (1 - t) + b * t; }
static inline float mx(V a) { return max(a.x, max(a.y, a.z)); }
struct Rng {
  uint64_t s;
  Rng(uint64_t a) {
    s = a * 0x9E3779B97F4A7C15ull + 0x1234567;
    next();
    next();
  }
  uint32_t next() {
    s = s * 6364136223846793005ull + 1442695040888963407ull;
    uint32_t x = ((s >> 18) ^ s) >> 27;
    uint32_t r = s >> 59;
    return (x >> r) | (x << ((-r) & 31));
  }
  float f() { return (next() >> 8) * (1.f / 16777216.f); }
};
// noise
static inline float h3(int x, int y, int z) {
  uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u * 3u + z * 1274126177u;
  h = (h ^ (h >> 13)) * 1274126177u;
  h ^= h >> 16;
  return (h & 0xffffff) / 16777215.f;
}
static float vn(V p) {
  int x = floorf(p.x), y = floorf(p.y), z = floorf(p.z);
  float a = p.x - x, b = p.y - y, c = p.z - z;
  a = a * a * (3 - 2 * a);
  b = b * b * (3 - 2 * b);
  c = c * c * (3 - 2 * c);
  auto L = [](float u, float v, float t) { return u + (v - u) * t; };
  return L(
      L(L(h3(x, y, z), h3(x + 1, y, z), a), L(h3(x, y + 1, z), h3(x + 1, y + 1, z), a), b),
      L(L(h3(x, y, z + 1), h3(x + 1, y, z + 1), a), L(h3(x, y + 1, z + 1), h3(x + 1, y + 1, z + 1), a), b),
      c);
}
static float fbm(V p, int o) {
  float s = 0, a = .5, n = 0;
  for (int i = 0; i < o; i++) {
    s += a * vn(p);
    n += a;
    p = V(p.z * 2.03f + 1.7f, p.x * 2.03f + 9.2f, p.y * 2.03f + 4.1f);
    a *= .5;
  }
  return s / n;
}
struct Mat {
  V a, b, e;
  float rough, f0, metal, nscale, bump, contrast, strat, trans, tex, tscale, tbump, tseed, round, sss, ior, coat;  // trans > 0: thin translucent sheet (leaves, cloth). trans < 0: clear water, -trans = murkiness per metre
};
#pragma pack(push, 1)
struct Hdr {
  int W, H, spp, depth, nt, nm, eW, eH;
  float cam[3], tgt[3], up[3], fov, lens, focus, sun[3], sunc[3], sunr, fogs, fogh, fogy;
  float fogc[3];
  float fogg;
  float port[12];
  int hasport;
  float clampv;
  float shx, shy;
  int seed;
  float fb[6];
  int hasfb;
  float envcam;
  float ortho;    // > 0: orthographic camera, this many metres tall
  int ntex;       // texture maps in the file
  int texnear;    // 1 = blocky nearest-neighbour texture lookup
  float aosz;     // reach of the contact-shade guide layer
  float snow, vary, grime, wear, detile, micro;  // whole-scene looks, 0 = off
};
#pragma pack(pop)
Hdr H;
vector<Mat> M;
struct Tri {
  V p, e1, e2;
  V n0, n1, n2;
  V l0, l1, l2;  // object-space position, so textures stick to a part when it is moved or turned
  int m, o;
};
struct Tex {
  int n;
  vector<float> d;  // n*n*7: r g b height rough tint metal
};
vector<Tex> X;
vector<Tri> T;
vector<float> E;
struct Node {
  V lo;
  int l;
  V hi;
  int n;
};
vector<Node> N;
static void build() {
  int n = T.size();
  vector<int> id(n);
  vector<V> c(n), lo(n), hi(n);
  for (int i = 0; i < n; i++) {
    id[i] = i;
    V a = T[i].p, b = a + T[i].e1, d = a + T[i].e2;
    lo[i] = V(min(a.x, min(b.x, d.x)), min(a.y, min(b.y, d.y)), min(a.z, min(b.z, d.z)));
    hi[i] = V(max(a.x, max(b.x, d.x)), max(a.y, max(b.y, d.y)), max(a.z, max(b.z, d.z)));
    c[i] = (lo[i] + hi[i]) * .5;
  }
  N.reserve(2 * n);
  N.push_back({V(), 0, V(), n});
  struct S {
    int nd, b, e;
  };
  vector<S> st{{0, 0, n}};
  auto ax = [](V& v, int a) -> float& { return a == 0 ? v.x : a == 1 ? v.y : v.z; };
  while (!st.empty()) {
    S s = st.back();
    st.pop_back();
    V l(1e30f), h(-1e30f), cl(1e30f), ch(-1e30f);
    for (int i = s.b; i < s.e; i++) {
      int k = id[i];
      for (int a = 0; a < 3; a++) {
        ax(l, a) = min(ax(l, a), ax(lo[k], a));
        ax(h, a) = max(ax(h, a), ax(hi[k], a));
        ax(cl, a) = min(ax(cl, a), ax(c[k], a));
        ax(ch, a) = max(ax(ch, a), ax(c[k], a));
      }
    }
    N[s.nd].lo = l;
    N[s.nd].hi = h;
    int cnt = s.e - s.b;
    if (cnt <= 3) {
      N[s.nd].l = s.b;
      N[s.nd].n = cnt;
      continue;
    }
    float best = 1e30f;
    int ba = -1, bb = 0;
    const int B = 16;
    for (int a = 0; a < 3; a++) {
      float w = ax(ch, a) - ax(cl, a);
      if (w < 1e-9f) continue;
      int bc[B] = {0};
      V bl[B], bh[B];
      for (int i = 0; i < B; i++) {
        bl[i] = V(1e30f);
        bh[i] = V(-1e30f);
      }
      for (int i = s.b; i < s.e; i++) {
        int k = id[i];
        int q = min(B - 1, int(B * (ax(c[k], a) - ax(cl, a)) / w));
        bc[q]++;
        for (int d = 0; d < 3; d++) {
          ax(bl[q], d) = min(ax(bl[q], d), ax(lo[k], d));
          ax(bh[q], d) = max(ax(bh[q], d), ax(hi[k], d));
        }
      }
      float ra[B];
      int rc[B];
      V x(1e30f), y(-1e30f);
      int cc = 0;
      auto ar = [](V l, V h) {
        V d = h - l;
        return d.x < 0 ? 0.f : d.x * d.y + d.y * d.z + d.z * d.x;
      };
      for (int i = B - 1; i > 0; i--) {
        for (int d = 0; d < 3; d++) {
          ax(x, d) = min(ax(x, d), ax(bl[i], d));
          ax(y, d) = max(ax(y, d), ax(bh[i], d));
        }
        cc += bc[i];
        ra[i] = ar(x, y);
        rc[i] = cc;
      }
      x = V(1e30f);
      y = V(-1e30f);
      cc = 0;
      for (int i = 0; i < B - 1; i++) {
        for (int d = 0; d < 3; d++) {
          ax(x, d) = min(ax(x, d), ax(bl[i], d));
          ax(y, d) = max(ax(y, d), ax(bh[i], d));
        }
        cc += bc[i];
        float co = ar(x, y) * cc + ra[i + 1] * rc[i + 1];
        if (cc && rc[i + 1] && co < best) {
          best = co;
          ba = a;
          bb = i;
        }
      }
    }
    int mid;
    if (ba < 0)
      mid = (s.b + s.e) / 2;
    else {
      float w = ax(ch, ba) - ax(cl, ba), l0 = ax(cl, ba);
      mid = partition(id.begin() + s.b, id.begin() + s.e,
                      [&](int k) { return min(B - 1, int(B * (ax(c[k], ba) - l0) / w)) <= bb; }) -
            id.begin();
      if (mid == s.b || mid == s.e) mid = (s.b + s.e) / 2;
    }
    int L = N.size();
    N.push_back({});
    N.push_back({});
    N[s.nd].l = L;
    N[s.nd].n = 0;
    st.push_back({L, s.b, mid});
    st.push_back({L + 1, mid, s.e});
  }
  vector<Tri> t2(n);
  for (int i = 0; i < n; i++) t2[i] = T[id[i]];
  T.swap(t2);
}
struct Hit {
  float t, u, v;
  int i;
};
static inline float bx(const Node& n, V o, V id, float t) {
  float a = (n.lo.x - o.x) * id.x, b = (n.hi.x - o.x) * id.x, c = (n.lo.y - o.y) * id.y,
        d = (n.hi.y - o.y) * id.y, e = (n.lo.z - o.z) * id.z, f = (n.hi.z - o.z) * id.z;
  float t0 = max(max(min(a, b), min(c, d)), max(min(e, f), 0.f)),
        t1 = min(min(max(a, b), max(c, d)), min(max(e, f), t));
  return t0 <= t1 ? t0 : 1e30f;
}
static bool trace(V o, V d, Hit& h, bool any) {
  V id(1 / (fabsf(d.x) < 1e-12f ? 1e-12f : d.x), 1 / (fabsf(d.y) < 1e-12f ? 1e-12f : d.y),
       1 / (fabsf(d.z) < 1e-12f ? 1e-12f : d.z));
  int st[96], sp = 0;
  int c = 0;
  bool f = false;
  if (bx(N[0], o, id, h.t) > 1e29f) return false;
  while (1) {
    const Node& n = N[c];
    if (n.n) {
      for (int i = n.l; i < n.l + n.n; i++) {
        const Tri& t = T[i];
        if (any && (M[t.m].trans < 0 || M[t.m].ior > 0)) continue;  // clear water and glass cast no shadow
        V p = cross(d, t.e2);
        float det = dot(t.e1, p);
        if (fabsf(det) < 1e-14f) continue;
        float iv = 1 / det;
        V s = o - t.p;
        float u = dot(s, p) * iv;
        if (u < 0 || u > 1) continue;
        V q = cross(s, t.e1);
        float v = dot(d, q) * iv;
        if (v < 0 || u + v > 1) continue;
        float tt = dot(t.e2, q) * iv;
        if (tt > 1e-4f && tt < h.t) {
          h = {tt, u, v, i};
          f = true;
          if (any) return true;
        }
      }
    } else {
      float a = bx(N[n.l], o, id, h.t), b = bx(N[n.l + 1], o, id, h.t);
      int x = n.l, y = n.l + 1;
      if (a > b) {
        swap(a, b);
        swap(x, y);
      }
      if (a < 1e29f) {
        if (b < 1e29f) st[sp++] = y;
        c = x;
        continue;
      }
    }
    if (!sp) break;
    c = st[--sp];
  }
  return f;
}
static V env(V d) {
  if (!H.eW) return V(0);
  float u = atan2f(d.x, d.z) / (2 * M_PI) + .5f, v = acosf(max(-1.f, min(1.f, d.y))) / M_PI;
  float x = u * H.eW - .5f, y = v * H.eH - .5f;
  int x0 = floorf(x), y0 = floorf(y);
  float fx = x - x0, fy = y - y0;
  auto g = [&](int a, int b) {
    a = (a % H.eW + H.eW) % H.eW;
    b = max(0, min(H.eH - 1, b));
    float* p = &E[(b * (size_t)H.eW + a) * 3];
    return V(p[0], p[1], p[2]);
  };
  return mix(mix(g(x0, y0), g(x0 + 1, y0), fx), mix(g(x0, y0 + 1), g(x0 + 1, y0 + 1), fx), fy);
}
// clip a ray to the fog bounding box; returns false if it misses
static bool fogclip(V o, V d, float& a, float& b) {
  if (!H.hasfb) return true;
  const float* q = H.fb;
  float O[3] = {o.x, o.y, o.z}, D[3] = {d.x, d.y, d.z};
  for (int k = 0; k < 3; k++) {
    float i = 1 / (fabsf(D[k]) < 1e-12f ? 1e-12f : D[k]);
    float u = (q[k] - O[k]) * i, v = (q[k + 3] - O[k]) * i;
    if (u > v) swap(u, v);
    a = max(a, u);
    b = min(b, v);
  }
  return a < b;
}
static float od0(V o, V d, float t);
static float od(V o, V d, float t) {
  if (H.fogs <= 0) return 0;
  float a = 0, b = t;
  if (!fogclip(o, d, a, b)) return 0;
  return od0(o + d * a, d, b - a);
}
static float od0(V o, V d, float t) {
  if (H.fogs <= 0) return 0;
  t = min(t, 1e6f);
  if (H.fogh <= 0) return H.fogs * t;
  float s = H.fogs * expf(-(o.y - H.fogy) / H.fogh);
  float k = d.y / H.fogh;
  if (fabsf(k * t) < 1e-4f) return s * t;
  return s * (1 - expf(max(-60.f, min(60.f, -k * t)))) / k;
}
static float freeflight(V o, V d, float xi) {
  float tau = -logf(max(1e-9f, 1 - xi));
  if (H.fogh <= 0) return tau / H.fogs;
  float s = H.fogs * expf(-(o.y - H.fogy) / H.fogh);
  float k = d.y / H.fogh;
  if (fabsf(k) < 1e-6f) return tau / s;
  float a = 1 - tau * k / s;
  if (a <= 0) return 1e30f;
  return -logf(a) / k;
}
static void onb(V n, V& a, V& b) {
  a = norm(fabsf(n.y) < .99f ? cross(n, V(0, 1, 0)) : cross(n, V(1, 0, 0)));
  b = cross(n, a);
}
static float hg(float c) {
  float g = H.fogg;
  return (1 - g * g) / (4 * M_PI * powf(max(1e-4f, 1 + g * g - 2 * g * c), 1.5f));
}
vector<int> L;
vector<double> Lc;
double Ltot = 0;
vector<float> Lp, Gc;  // chance of picking each lamp triangle; running weight of each lamp object
vector<int> Ga;        // where each lamp object starts in L
struct Sf {
  V p, n, ng, alb;
  float rough, f0, metal;
  V e;
  float trans, coat = 0, sss = 0;
  bool matte = false;  // leave the shine out (used when light comes out of a soft material)
};
static V brdf(const Sf& s, V wo, V wi) {
  float c = dot(s.n, wi);
  if (c <= 0) return s.trans > 0 ? s.alb * (s.trans / M_PI * -c) : V(0);
  V h = norm(wo + wi);
  float a = s.rough * s.rough;
  V r = s.alb * ((1 - s.metal) * (1 - max(0.f, s.trans)) * (1 / M_PI));
  if (s.rough >= .18f && !s.matte) {
    float nh = max(0.f, dot(s.n, h)), nv = max(1e-3f, dot(s.n, wo));
    float d = nh * nh * (a * a - 1) + 1;
    float D = a * a / (M_PI * d * d);
    float k = a * .5f;
    float G = 1 / ((nv * (1 - k) + k) * (c * (1 - k) + k)) * .25f;
    V F0 = mix(V(s.f0), s.alb, s.metal);
    float fc = powf(1 - max(0.f, dot(h, wo)), 5);
    V F = F0 + (V(1) - F0) * fc;
    r = r + F * (D * G);
  }
  if (s.coat > 0 && !s.matte) {  // thin glossy layer on top
    float nh = max(0.f, dot(s.n, h)), nv = max(1e-3f, dot(s.n, wo)), A = .036f;
    float d = nh * nh * (A * A - 1) + 1, k = A * .5f;
    float F = s.coat * (.045f + .955f * powf(1 - max(0.f, dot(h, wo)), 5));
    r = r * (1 - F) + V(F * A * A / (M_PI * d * d) * .25f / ((nv * (1 - k) + k) * (c * (1 - k) + k)));
  }
  return r * c;
}
static V direct(const Sf* s, V p, V wo, Rng& r) {
  V o = V(0);
  auto ev = [&](V wi) {
    return s ? brdf(*s, wo, wi) : V(hg(-dot(wo, wi))) * V(H.fogc[0], H.fogc[1], H.fogc[2]);
  };
  auto start = [&](V wi) { return s ? p + s->ng * ((1e-3f + 1e-5f * len(p)) * (dot(s->ng, wi) < 0 ? -1.f : 1.f)) : p; };
  V so = p;
  if (H.sunc[0] + H.sunc[1] + H.sunc[2] > 0) {
    V d = norm(V(H.sun[0], H.sun[1], H.sun[2]));
    V a, b;
    onb(d, a, b);
    float q = sqrtf(r.f()) * H.sunr, f = 6.2831853f * r.f();
    d = norm(d + a * (q * cosf(f)) + b * (q * sinf(f)));
    V k = ev(d);
    if (mx(k) > 0) {
      Hit h{1e30f, 0, 0, -1};
      if (!trace(start(d), d, h, true)) o = o + k * V(H.sunc[0], H.sunc[1], H.sunc[2]) * expf(-od(p, d, 1e5f));
    }
  }
  if (H.hasport) {
    float* q = H.port;
    V P(q[0], q[1], q[2]), A(q[3], q[4], q[5]), B(q[6], q[7], q[8]);
    V x = P + A * r.f() + B * r.f();
    V d = x - so;
    float D = len(d);
    d = d / D;
    V nn = cross(A, B);
    float ar = len(nn);
    nn = nn / ar;
    V k = ev(d);
    if (mx(k) > 0) {
      Hit h{1e30f, 0, 0, -1};
      if (!trace(start(d), d, h, true))
        o = o + k * env(d) * (fabsf(dot(nn, d)) * ar / (D * D)) * expf(-od(p, d, D));
    }
  }
  if (Ltot > 0) {
    // weigh up a handful of lamps by what they really give this spot, then follow one of them
    const int K = s ? 7 : 4;
    float W = 0, best = 0, bD = 0;
    V bk(0), bd(0);
    for (int q = 0; q < K; q++) {
      int i;
      if (r.f() < .35f) {
        i = lower_bound(Lc.begin(), Lc.end(), r.f() * Ltot) - Lc.begin();
      } else {
        int g = lower_bound(Gc.begin(), Gc.end(), r.f() * Gc.back()) - Gc.begin();
        g = min(g, (int)Gc.size() - 1);
        float lo = Ga[g] ? Lc[Ga[g] - 1] : 0, hi = Lc[Ga[g + 1] - 1];
        i = lower_bound(Lc.begin() + Ga[g], Lc.begin() + Ga[g + 1], lo + (hi - lo) * r.f()) - Lc.begin();
        i = min(i, Ga[g + 1] - 1);
      }
      i = min(i, (int)L.size() - 1);
      float pp = Lp[i];
      const Tri& t = T[L[i]];
      float su = sqrtf(r.f()), b0 = 1 - su, b1 = r.f() * su;
      V y = t.p + t.e1 * b0 + t.e2 * b1;
      V nn = cross(t.e1, t.e2);
      float ar = .5f * len(nn);
      nn = nn / (2 * ar);
      V d = y - so;
      float D = len(d);
      d = d / D;
      float c = fabsf(dot(nn, d));
      if (c <= 1e-4f) continue;
      V k = ev(d) * M[t.m].e * (c * ar / (D * D));
      float ph = (k.x + k.y + k.z) / 3;
      if (!(ph > 0)) continue;
      float w = ph / pp;
      W += w;
      if (r.f() * W < w) best = ph, bk = k, bd = d, bD = D;
    }
    if (best > 0) {
      Hit h{bD * (1 - 1e-3f) - 1e-4f, 0, 0, -1};
      if (!trace(start(bd), bd, h, true)) o = o + bk * (W / K / best) * expf(-od(p, bd, bD));
    }
  }
  return o;
}
static void texel(const Tex& t, float u, float v, float* o) {
  u = (u - floorf(u)) * t.n;
  v = (v - floorf(v)) * t.n;
  if (H.texnear) {
    const float* p = &t.d[(min(t.n - 1, (int)v) * (size_t)t.n + min(t.n - 1, (int)u)) * 7];
    for (int k = 0; k < 7; k++) o[k] = p[k];
    return;
  }
  u -= .5f;
  v -= .5f;
  int x = floorf(u), y = floorf(v);
  float a = u - x, b = v - y;
  auto g = [&](int i, int j) { return &t.d[(((j + t.n) % t.n) * (size_t)t.n + (i + t.n) % t.n) * 7]; };
  const float *p = g(x, y), *q = g(x + 1, y), *r = g(x, y + 1), *s = g(x + 1, y + 1);
  for (int k = 0; k < 7; k++) o[k] = (p[k] * (1 - a) + q[k] * a) * (1 - b) + (r[k] * (1 - a) + s[k] * a) * b;
}
// box-projected texture lookup in object space; changes albedo, roughness, metalness and the normal
static void texture(Sf& s, const Tri& t, const Mat& m, float u, float v) {
  const Tex& x = X[(int)m.tex - 1];
  V p = (t.l0 * (1 - u - v) + t.l1 * u + t.l2 * v) * (1 / fabsf(m.tscale)) + V(.137f, .291f, .523f) * m.tseed;
  V le1 = t.l1 - t.l0, le2 = t.l2 - t.l0, ln = norm(cross(le1, le2));
  V w(powf(fabsf(ln.x), 6), powf(fabsf(ln.y), 6), powf(fabsf(ln.z), 6));
  w = w / (w.x + w.y + w.z);
  float o[7] = {0}, q[7], a[7], b[7];
  V g(0);
  const float e = 1.f / x.n;
  float mixb = 0;
  const bool laid = m.tscale < 0;  // bricks, tiles, boards: the pattern must stay straight, so no rotated copy
  if (H.detile > 0 && !laid) mixb = max(0.f, min(1.f, (fbm(p * .9f + V(5.1f, 2.3f, 7.7f), 3) - .46f) * 12)) * H.detile;
  auto side = [&](float k, float U, float V_, V du, V dv) {
    if (k < .02f) return;
    texel(x, U, V_, q);
    texel(x, U + e, V_, a);
    texel(x, U, V_ + e, b);
    if (mixb > 0) {  // a second copy from elsewhere in the texture, blended in by noise, hides the repeat
      float q2[7], a2[7], b2[7], c0 = .8192f, s0 = .5736f, S = .37f;
      float U2 = (U * c0 - V_ * s0) * 1.13f + S, V2 = (U * s0 + V_ * c0) * 1.13f + .61f;
      texel(x, U2, V2, q2);
      texel(x, U2 + e, V2, a2);
      texel(x, U2, V2 + e, b2);
      for (int i = 0; i < 7; i++) {
        q[i] += (q2[i] - q[i]) * mixb;
        a[i] += (a2[i] - a[i]) * mixb;
        b[i] += (b2[i] - b[i]) * mixb;
      }
    }
    if (H.micro > 0 && laid) {
      float l = fbm(V(U, V_, k) * 46.f, 3) - .5f;
      for (int i = 0; i < 3; i++) q[i] *= 1 + l * H.micro * .35f;
    } else if (H.micro > 0) {  // fine grain from the same texture, several times smaller
      float q2[7], a2[7], b2[7], f = 7.3f;
      texel(x, U * f, V_ * f, q2);
      texel(x, U * f + e, V_ * f, a2);
      texel(x, U * f, V_ * f + e, b2);
      float l = (q2[0] + q2[1] + q2[2]) / 3, w = H.micro * .35f;
      for (int i = 0; i < 3; i++) q[i] *= 1 + (l - .8f) * w;
      q[4] *= 1 + (q2[4] - 1) * w;
      a[3] += (a2[3] - q2[3]) * w * .6f;
      b[3] += (b2[3] - q2[3]) * w * .6f;
    }
    for (int i = 0; i < 7; i++) o[i] += k * q[i];
    g = g + (du * (a[3] - q[3]) + dv * (b[3] - q[3])) * k;
  };
  side(w.x, p.z, -p.y, V(0, 0, 1), V(0, -1, 0));
  side(w.y, p.x, p.z, V(1, 0, 0), V(0, 0, 1));
  side(w.z, p.x, -p.y, V(1, 0, 0), V(0, -1, 0));
  V c(o[0], o[1], o[2]);
  s.alb = c * mix(V(1), s.alb, max(0.f, min(1.f, o[5])));
  s.alb = V(min(.95f, s.alb.x), min(.95f, s.alb.y), min(.95f, s.alb.z));
  s.rough = max(.03f, min(1.f, s.rough * o[4]));
  s.metal = max(s.metal * o[5], o[6]);
  if (m.tbump > 0) {
    V A = norm(le1), C = ln, B = cross(C, A);
    V wA = norm(t.e1), wC = norm(cross(t.e1, t.e2)), wB = cross(wC, wA);
    V G = (wA * dot(g, A) + wB * dot(g, B)) * (x.n * m.tbump * .02f);
    s.n = norm(s.n - (G - s.n * dot(G, s.n)));
  }
}
static Sf surf(V o, V d, const Hit& h, bool guide = false) {
  const Tri& t = T[h.i];
  const Mat& m = M[t.m];
  Sf s;
  s.p = o + d * h.t;
  s.ng = norm(cross(t.e1, t.e2));
  s.n = norm(t.n0 * (1 - h.u - h.v) + t.n1 * h.u + t.n2 * h.v);
  if (dot(s.ng, d) > 0) s.ng = s.ng * -1;
  if (dot(s.n, s.ng) < 0) s.n = s.n * -1;
  float n = .5f;
  if (m.nscale > 0) {
    // sprites: the clay texture sticks to each part, so it never crawls while a character moves
    V q = (H.spp > 0 ? s.p : t.l0 * (1 - h.u - h.v) + t.l1 * h.u + t.l2 * h.v) * m.nscale;
    if (m.strat > 0 && m.strat < 2) q = V(q.x * (1 - m.strat * .8f), q.y * (1 + m.strat * 5), q.z * (1 - m.strat * .8f));
    n = fbm(q, 5);
    n = max(0.f, min(1.f, (n - .5f) * m.contrast + .5f));
    if (m.bump > 0 && (!guide || H.spp == 0)) {
      float e = .35f;
      V g;
      float b0 = fbm(q * 2.f, 4);
      g = V(fbm(q * 2.f + V(e, 0, 0), 4) - b0, fbm(q * 2.f + V(0, e, 0), 4) - b0,
            fbm(q * 2.f + V(0, 0, e), 4) - b0);
      s.n = norm(s.n - (g - s.n * dot(g, s.n)) * (m.bump * 4));
    }
  }
  if (dot(s.n, d) > -.02f) s.n = norm(s.n - d * (dot(s.n, d) + .03f));
  if (m.strat >= 2) {  // banded rock: this material and the next three alternate by warped height
    static const int B[18] = {0, 1, 0, 2, 0, 3, 0, 1, 2, 0, 1, 0, 3, 0, 2, 1, 0, 0};
    float h = (s.p.y + 5 * fbm(V(s.p.x * .05f, 0, s.p.z * .05f), 3) + .9f * fbm(s.p * .8f, 4)) / 2.7f + 40;
    int i0 = (int)floorf(h);
    float w = min(1.f, (h - i0) / .06f);
    const Mat &m0 = M[t.m + B[i0 % 18]], &m1 = M[t.m + B[(i0 + 17) % 18]];
    s.alb = mix(mix(m1.a, m1.b, n), mix(m0.a, m0.b, n), w);
  } else
    s.alb = mix(m.a, m.b, n);
  s.rough = m.rough * (.8f + .4f * n);
  s.f0 = m.f0;
  s.metal = m.metal;
  s.e = m.e;
  s.trans = m.trans;
  s.coat = m.coat;
  s.sss = m.sss;
  if (H.vary > 0) {  // every part slightly different, like hand-painted or weathered things are
    float a = h3(t.o, 7, 3) - .5f, b = h3(t.o, 1, 9) - .5f;
    s.alb = s.alb * V(1 + H.vary * (a + .35f * b), 1 + H.vary * a, 1 + H.vary * (a - .35f * b));
  }
  if (m.tex > 0 && H.ntex && !guide) {
    texture(s, t, m, h.u, h.v);
    if (dot(s.n, d) > -.02f) s.n = norm(s.n - d * (dot(s.n, d) + .03f));
  }
  return s;
}
// average the surface direction over a small ball: makes hard 3D edges look rounded, and tells edges from corners
static float roundoff(Sf& s, const Hit& h, V d, float rad, Rng& r) {
  const Tri& t = T[h.i];
  V a, b, sum = s.n * 2.f;
  onb(s.ng, a, b);
  float bend = 0;
  int got = 0;
  for (int k = 0; k < 4; k++) {
    float q = r.f(), R = rad * sqrtf(r.f()), f = 6.2831853f * r.f();
    V ax = s.ng, u = a, v = b;
    if (q > .5f) {
      ax = q > .75f ? a : b;
      u = q > .75f ? b : a;
      v = s.ng;
      if (r.f() < .5f) ax = ax * -1;
    }
    float half = sqrtf(max(1e-10f, rad * rad - R * R));
    V o = s.p + u * (R * cosf(f)) + v * (R * sinf(f)) + ax * half;
    Hit z{2 * half, 0, 0, -1};
    if (!trace(o, ax * -1, z, false)) {
      if (q <= .5f) bend -= .7f;
      continue;
    }
    const Tri& w = T[z.i];
    if (w.o != t.o || w.m != t.m) continue;
    V n = norm(w.n0 * (1 - z.u - z.v) + w.n1 * z.u + w.n2 * z.v);
    if (dot(n, ax) < 0) n = n * -1;
    V p = o - ax * z.t;
    bend += dot(p - s.p, s.ng) / rad;
    sum = sum + n;
    got++;
  }
  s.n = norm(sum);
  if (dot(s.n, d) > -.02f) s.n = norm(s.n - d * (dot(s.n, d) + .03f));
  return bend * .25f;  // below 0: outer edge, above 0: inner corner
}
// snow that has settled on whatever faces up and has open sky above it
static void snowfall(Sf& s, Rng& r) {
  float n = fbm(s.p * 2.3f, 4), up = s.n.y + (n - .5f) * .7f;
  float k = max(0.f, min(1.f, (up - (.92f - .62f * H.snow)) * 7));
  if (k <= 0 || s.ng.y < -.1f) return;
  V e = norm(V((r.f() - .5f) * 1.1f, 1, (r.f() - .5f) * 1.1f));
  Hit z{4.f, 0, 0, -1};
  if (trace(s.p + s.ng * 2e-3f, e, z, true)) return;
  if (r.f() > k) return;
  float f = fbm(s.p * 38, 2) - .5f;
  s.alb = V(.86f, .895f, .955f) * (1 + .10f * f);
  s.rough = .85f;
  s.metal = 0;
  s.coat = 0;
  s.trans = 0;
  s.sss = .012f;
  V q = s.p * 260;
  float c = h3(floorf(q.x), floorf(q.y), floorf(q.z));
  float b = .30f;
  if (c > .988f) {  // a flake that happens to face you
    s.rough = .2f;
    s.f0 = .9f;
    b = 1.6f;
  }
  s.n = norm(s.n + V(h3(floorf(q.x), floorf(q.z), 5) - .5f, .25f, h3(floorf(q.z), floorf(q.x), 8) - .5f) * b);
}
static void aging(Sf& s, float bend, Rng& r) {
  float n = fbm(s.p * 5.f, 4), m = fbm(s.p * 23.f, 3);
  if (H.wear > 0) {
    float k = max(0.f, min(1.f, (-bend * 2.2f - .30f + (n - .5f) * 1.6f + (m - .5f) * .8f) * 3)) * H.wear;
    float g = (s.alb.x + s.alb.y + s.alb.z) / 3;
    s.alb = mix(s.alb, V(g, g * .97f, g * .92f) * .55f + V(.20f, .185f, .165f), k * .8f);
    s.rough = s.rough * (1 - k * .25f);
  }
  if (H.grime > 0) {
    V a, b;
    onb(s.n, a, b);
    float x = r.f(), f = 6.2831853f * r.f(), q = sqrtf(x);
    V e = norm(s.n * sqrtf(1 - x) + a * (q * cosf(f)) + b * (q * sinf(f)));
    Hit z{H.aosz * .45f, 0, 0, -1};
    float k = trace(s.p + s.ng * 1e-3f, e, z, true) ? 1 - z.t : 0;
    k = (k > 0 ? 1.f : 0.f) * max(0.f, min(1.f, (n - .30f) * 3.2f)) * .85f + max(0.f, min(1.f, (n - .56f) * 4)) * .30f * max(0.f, s.n.y);
    k = min(1.f, k * H.grime);
    s.alb = mix(s.alb, s.alb * V(.42f, .36f, .28f) + V(.012f, .009f, .006f), k);
    s.rough = min(1.f, s.rough * (1 + k * .8f));
  }
}
static V radiance(V o, V d, V back, Rng& r, V* aA, V* aN, float* aD) {  // back: where in the sky this pixel looks
  V c(0), th(1);
  bool spec = true;
  float murk = 0;  // > 0 while the path is under clear water or inside glass
  bool inside = false;
  int clear = 0;
  V wtint(1);
  for (int b = 0; b < H.depth; b++) {
    Hit h{1e30f, 0, 0, -1};
    bool hit = trace(o, d, h, false);
    Sf s;
    if (hit) s = surf(o, d, h);
    if (hit && M[T[h.i].m].ior <= 0 && mx(s.e) <= 0 && s.trans == 0) {
      const Mat& m = M[T[h.i].m];
      float bend = 0;
      if (m.round > 0 && b == 0) bend = roundoff(s, h, d, m.round, r);
      if (H.wear > 0 || H.grime > 0) aging(s, bend, r);
    }
    if (hit && H.snow > 0 && mx(s.e) <= 0 && M[T[h.i].m].ior <= 0 && s.trans >= 0 && s.sss >= 0) snowfall(s, r);
    if (b == 0) {
      *aA = hit ? s.alb : V(0);
      *aN = hit ? s.n : V(0);
      *aD = hit ? h.t : 0;
      if (hit && mx(s.e) > 0) *aA = V(1);
    }
    if (H.fogs > 0) {
      float ta = 0, tb = hit ? h.t : 1e5f;
      float t = fogclip(o, d, ta, tb) ? ta + freeflight(o + d * ta, d, r.f()) : 1e30f;
      if (t < tb) {
        V p = o + d * t;
        V l = direct(nullptr, p, d * -1, r);
        V k = th * l;
        if (b) {
          float m = mx(k);
          if (m > H.clampv) k = k * (H.clampv / m);
        }
        c = c + k;
        float g = H.fogg, x = r.f(), ct;
        if (fabsf(g) < 1e-3f)
          ct = 1 - 2 * x;
        else {
          float q = (1 - g * g) / (1 - g + 2 * g * x);
          ct = (1 + g * g - q * q) / (2 * g);
        }
        float st = sqrtf(max(0.f, 1 - ct * ct)), f = 6.2831853f * r.f();
        V a, bb;
        onb(d, a, bb);
        d = norm(d * ct + a * (st * cosf(f)) + bb * (st * sinf(f)));
        o = p;
        th = th * V(H.fogc[0], H.fogc[1], H.fogc[2]);
        spec = false;
        goto rr;
      }
    }
    if (hit && murk > 0) th = th * V(powf(wtint.x, h.t * murk), powf(wtint.y, h.t * murk), powf(wtint.z, h.t * murk));
    if (hit && M[T[h.i].m].ior > 0) {  // glass and ice
      const Mat& m = M[T[h.i].m];
      float cs = min(1.f, fabsf(dot(s.n, d))), eta = inside ? m.ior : 1 / m.ior, k = 1 - eta * eta * (1 - cs * cs);
      float R0 = (m.ior - 1) / (m.ior + 1), F = R0 * R0;
      F = k <= 0 ? 1 : F + (1 - F) * powf(1 - (inside ? sqrtf(k) : cs), 5);
      if (r.f() < F) {
        d = norm(d - s.n * (2 * dot(d, s.n)));
      } else {
        d = norm(d * eta + s.n * (eta * cs - sqrtf(max(0.f, k))));
        inside = !inside;
        murk = inside ? max(0.f, m.coat) : 0;
        wtint = m.a;
      }
      o = s.p + d * (1e-4f + 1e-6f * len(s.p));
      // spec stays as it was: shadow rays already pass through glass, so a bounced ray must not count the lamp again
      if (++clear < 9) b--;
      continue;
    }
    if (hit && M[T[h.i].m].trans < 0) {
      const Mat& m = M[T[h.i].m];
      bool entering = d.y < 0;
      float cs = fabsf(dot(s.n, d)), F = m.f0 + (1 - m.f0) * powf(1 - cs, 5);
      if (entering && r.f() < F) {
        V nd = norm(d - s.n * (2 * dot(d, s.n)));
        if (nd.y < .002f) nd.y = .002f;
        d = norm(nd);
        o = s.p + V(0, 1e-3f + 1e-5f * len(s.p), 0);
      } else {
        float eta = entering ? .75f : 1.f;
        V t = d * eta + s.n * (eta * cs - sqrtf(max(0.f, 1 - eta * eta * (1 - cs * cs))));
        d = norm(t);
        murk = entering ? -m.trans : 0;
        wtint = m.a;
        o = s.p + d * (1e-4f + 1e-6f * len(s.p));
      }
      spec = true;
      continue;
    }
    if (!hit) {
      if (spec || !H.hasport) {
        V k = th * env(b ? d : back) * (b ? 1.f : H.envcam);
        if (b) {
          float m = mx(k);
          if (m > H.clampv) k = k * (H.clampv / m);
        }
        c = c + k;
      }
      break;
    }
    if (mx(s.e) > 0) {
      if (spec) c = c + th * s.e;
      break;
    }
    {
      V wo = d * -1;
      V l;
      Sf s2 = s;
      V leak(1);
      bool soft = s.sss > 0 && b == 0;
      if (soft) {  // light goes in here and comes out nearby; red travels furthest
        const float D[3] = {s.sss, s.sss * .55f, s.sss * .34f};
        int c0 = min(2, int(r.f() * 3));
        float q = max(1e-5f, -D[c0] * logf(max(1e-6f, 1 - r.f()))), f = 6.2831853f * r.f();
        V a, b_;
        onb(s.n, a, b_);
        float up = q * 1.2f + s.sss * .5f;
        V from = s.p + a * (q * cosf(f)) + b_ * (q * sinf(f)) + s.n * up;
        Hit z{2.4f * up, 0, 0, -1};
        if (trace(from, s.n * -1, z, false) && T[z.i].m == T[h.i].m) {
          Sf e = surf(from, s.n * -1, z);
          e.alb = mix(e.alb, s.alb, .35f);
          e.sss = s.sss;
          e.rough = s.rough, e.f0 = s.f0, e.metal = s.metal, e.coat = s.coat, e.trans = 0;
          if (M[T[z.i].m].round > 0) e.n = norm(e.n + s.n * .5f);
          s2 = e;
          float w[3], av = 0;
          for (int i = 0; i < 3; i++) {
            w[i] = expf(-q / D[i]) / D[i];
            av += w[i] / 3;
          }
          leak = V(w[0] / av, w[1] / av, w[2] / av);
        }
        Sf top = s;
        top.alb = s.metal > .5f ? s.alb : V(0);
        s2.matte = true;
        V face = norm(s2.ng + wo * .0f);
        l = th * (direct(&top, s.p, wo, r) + direct(&s2, s2.p, face, r) * leak);
      } else
        l = th * direct(&s, s.p, wo, r);
      if (b) {
        float m = mx(l);
        if (m > H.clampv) l = l * (H.clampv / m);
      }
      c = c + l;
      float nv = max(0.f, dot(s.n, wo));
      V F0 = mix(V(s.f0), s.alb, s.metal);
      V F = F0 + (V(1) - F0) * (powf(1 - nv, 5) * (1 - s.rough * .7f));
      float ps = s.metal > .5f ? 1.f : max(.05f, min(.9f, mx(F)));
      V a, bb;
      if (s.coat > 0) {
        float Fc = s.coat * (.045f + .955f * powf(1 - nv, 5)), pc = max(.06f, min(.8f, Fc));
        if (r.f() < pc) {
          float A = .036f, x = r.f(), f = 6.2831853f * r.f();
          float ct = sqrtf((1 - x) / (1 + (A * A - 1) * x)), st = sqrtf(max(0.f, 1 - ct * ct));
          onb(s.n, a, bb);
          V hh = norm(s.n * ct + a * (st * cosf(f)) + bb * (st * sinf(f)));
          V nd = norm(d - hh * (2 * dot(d, hh)));
          if (dot(nd, s.ng) <= 0) break;
          d = nd;
          th = th * (Fc / pc);
          spec = false;
          o = s.p + s.ng * (1e-3f + 1e-5f * len(s.p));
          goto rr;
        }
        th = th * ((1 - Fc) / (1 - pc));
      }
      if (r.f() < ps) {
        float al = s.rough * s.rough;
        float x = r.f(), f = 6.2831853f * r.f();
        float ct = sqrtf((1 - x) / (1 + (al * al - 1) * x)), st = sqrtf(max(0.f, 1 - ct * ct));
        onb(s.n, a, bb);
        V hh = norm(s.n * ct + a * (st * cosf(f)) + bb * (st * sinf(f)));
        V nd = norm(d - hh * (2 * dot(d, hh)));
        if (dot(nd, s.ng) <= 0) break;
        d = nd;
        th = th * F * (1 / ps);
        spec = s.rough < .18f;
      } else {
        if (soft) {
          th = th * leak;
          s = s2;
        }
        float x = r.f(), f = 6.2831853f * r.f(), q = sqrtf(x);
        onb(s.n, a, bb);
        V nd = norm(s.n * sqrtf(1 - x) + a * (q * cosf(f)) + bb * (q * sinf(f)));
        if (dot(nd, s.ng) <= 0) break;
        if (s.trans > 0 && r.f() < s.trans) nd = nd - s.ng * (2 * dot(nd, s.ng));
        d = nd;
        th = th * s.alb * (V(1) - F) * (1 / (1 - ps));
        spec = false;
      }
      o = s.p + s.ng * ((1e-3f + 1e-5f * len(s.p)) * (dot(d, s.ng) < 0 ? -1.f : 1.f));
    }
  rr:
    if (b > 2) {
      float q = min(.95f, mx(th));
      if (r.f() > q) break;
      th = th / q;
    }
  }
  return c;
}
static void rd(void* p, size_t z, size_t n, FILE* f) {
  if (n && fread(p, z, n, f) != n) {
    fprintf(stderr, "scene file truncated or wrong version\n");
    exit(1);
  }
}
template <class F>
void par(int n, F f) {
  int k = thread::hardware_concurrency();
  atomic<int> a{0};
  vector<thread> t;
  for (int i = 0; i < k; i++)
    t.emplace_back([&] {
      int j;
      while ((j = a++) < n) f(j);
    });
  for (auto& x : t) x.join();
}
int main(int ac, char** av) {
  FILE* f = ac > 1 ? fopen(av[1], "rb") : nullptr;
  if (ac < 3 || !f) {
    fprintf(stderr, "usage: pathtracer scene.scn out.raw [scale] [spp]\n");
    return 1;
  }
  rd(&H, sizeof H, 1, f);
  if (ac > 3) {
    float s = atof(av[3]);
    H.W *= s;
    H.H *= s;
  }
  if (ac > 4) H.spp = atoi(av[4]);
  M.resize(H.nm);
  rd(M.data(), sizeof(Mat), H.nm, f);
  {
    vector<float> b((size_t)H.nt * 27);
    vector<int> m(H.nt), ob(H.nt);
    rd(b.data(), 4, b.size(), f);
    rd(m.data(), 4, H.nt, f);
    rd(ob.data(), 4, H.nt, f);
    T.resize(H.nt);
    for (int i = 0; i < H.nt; i++) {
      float* p = &b[i * 27ull];
      T[i].p = V(p[0], p[1], p[2]);
      T[i].e1 = V(p[3], p[4], p[5]) - T[i].p;
      T[i].e2 = V(p[6], p[7], p[8]) - T[i].p;
      T[i].n0 = V(p[9], p[10], p[11]);
      T[i].n1 = V(p[12], p[13], p[14]);
      T[i].n2 = V(p[15], p[16], p[17]);
      T[i].l0 = V(p[18], p[19], p[20]);
      T[i].l1 = V(p[21], p[22], p[23]);
      T[i].l2 = V(p[24], p[25], p[26]);
      T[i].m = m[i];
      T[i].o = ob[i];
    }
  }
  E.resize((size_t)H.eW * H.eH * 3);
  if (E.size()) rd(E.data(), 4, E.size(), f);
  X.resize(H.ntex);
  for (auto& x : X) {
    rd(&x.n, 4, 1, f);
    x.d.resize((size_t)x.n * x.n * 7);
    rd(x.d.data(), 4, x.d.size(), f);
  }
  fclose(f);
  build();
  for (int i = 0; i < (int)T.size(); i++)
    if (mx(M[T[i].m].e) > 0) {
      float w = mx(M[T[i].m].e) * .5f * len(cross(T[i].e1, T[i].e2));
      if (w <= 0) continue;
      Ltot += w;
      L.push_back(i);
      Lc.push_back(Ltot);
    }
  if (Ltot > 0) {
    float g = 0;
    for (size_t i = 0; i < L.size(); i++)
      if (!i || T[L[i]].o != T[L[i - 1]].o) Ga.push_back(i);
    Ga.push_back(L.size());
    for (size_t k = 0; k + 1 < Ga.size(); k++) Gc.push_back(g += powf(Lc[Ga[k + 1] - 1] - (Ga[k] ? Lc[Ga[k] - 1] : 0), .4f));
    Lp.resize(L.size());
    for (size_t k = 0; k + 1 < Ga.size(); k++) {
      float P = Lc[Ga[k + 1] - 1] - (Ga[k] ? Lc[Ga[k] - 1] : 0), pg = (Gc[k] - (k ? Gc[k - 1] : 0)) / g;
      for (int i = Ga[k]; i < Ga[k + 1]; i++) {
        float w = Lc[i] - (i ? Lc[i - 1] : 0);
        Lp[i] = max(1e-20f, float(.35f * w / Ltot + .65f * pg * w / max(1e-20f, P)));
      }
    }
  }
  int W = H.W, Ht = H.H;
  size_t n = (size_t)W * Ht;
  vector<V> C(n), C2(n), A(n), Nn(n);
  vector<float> D(n);
  V o(H.cam[0], H.cam[1], H.cam[2]), tg(H.tgt[0], H.tgt[1], H.tgt[2]),
      w = norm(tg - o), u = norm(cross(w, V(H.up[0], H.up[1], H.up[2]))), v = cross(u, w);
  float th = tanf(H.fov * .5f * M_PI / 180);
  vector<V> O(n, V(0));
  vector<float> WS(n, 0.f);
  if (H.spp > 0) {  // 0 samples: only the guide layers are wanted, which is all SPRITE and SCENE need
  par(Ht, [&](int y) {
    for (int x = 0; x < W; x++) {
      Rng r((uint64_t)(y * (uint64_t)W + x) * 7919 + H.seed);
      V s(0), s2(0), a(0), nn(0);
      float dd = 0;
      for (int i = 0; i < H.spp; i++) {
        float px = (2 * (x + r.f()) / W - 1) * th * W / Ht + H.shx,
              py = (1 - 2 * (y + r.f()) / Ht) * th + H.shy;
        V d = norm(w + u * px + v * py), oo = o, back = d;
        if (H.ortho > 0) {
          float k = H.ortho * .5f / th;
          oo = o + u * (px * k) + v * (py * k);
          d = w;
        } else if (H.lens > 0) {
          V fp = o + d * (H.focus / dot(d, w));
          float q = H.lens * sqrtf(r.f()), t = 6.2831853f * r.f();
          oo = o + u * (q * cosf(t)) + v * (q * sinf(t));
          d = norm(fp - oo);
        }
        V aa, an;
        float ad;
        V c = radiance(oo, d, H.ortho > 0 ? back : d, r, &aa, &an, &ad);
        if (!(c.x >= 0 && c.y >= 0 && c.z >= 0 && mx(c) < 1e8f)) c = V(0);
        float m = mx(c);
        if (m > H.clampv * 6) c = c * (H.clampv * 6 / m);
        s = s + c;
        s2 = s2 + c * c;
        a = a + aa;
        nn = nn + an;
        dd += ad;
      }
      float k = 1.f / H.spp;
      size_t i = y * (size_t)W + x;
      C[i] = s * k;
      V vv = (s2 * k - C[i] * C[i]) * (1.f / max(1, H.spp - 1));
      C2[i] = V(max(0.f, vv.x), max(0.f, vv.y), max(0.f, vv.z));
      A[i] = a * k;
      Nn[i] = nn * k;
      D[i] = dd * k;
    }
  });
  // NLM w/ features, offset-wise
  const int R = 8;
  const float kc = .55f;
  // smooth variance
  {
    vector<V> t = C2;
    par(Ht, [&](int y) {
      for (int x = 0; x < W; x++) {
        V s(0);
        int c = 0;
        for (int j = -1; j <= 1; j++)
          for (int i = -1; i <= 1; i++) {
            int X = x + i, Y = y + j;
            if (X < 0 || Y < 0 || X >= W || Y >= Ht) continue;
            s = s + t[Y * (size_t)W + X];
            c++;
          }
        C2[y * (size_t)W + x] = s * (1.f / c);
      }
    });
  }
  int nb = (Ht + 63) / 64;
  par(nb, [&](int bi) {
    int y0 = bi * 64, y1 = min(Ht, y0 + 64);
    int p0 = max(0, y0 - 3), p1 = min(Ht, y1 + 3);
    vector<float> q((size_t)W * (p1 - p0)), h(q.size());
    for (int dy = -R; dy <= R; dy++)
      for (int dx = -R; dx <= R; dx++) {
        for (int y = p0; y < p1; y++)
          for (int x = 0; x < W; x++) {
            int X = min(W - 1, max(0, x + dx)), Y = min(Ht - 1, max(0, y + dy));
            size_t i = y * (size_t)W + x, j = Y * (size_t)W + X;
            float s = 0;
            const float *ci = &C[i].x, *cj = &C[j].x, *vi = &C2[i].x, *vj = &C2[j].x;
            for (int k = 0; k < 3; k++) {
              float d = ci[k] - cj[k];
              s += (d * d - (vi[k] + min(vi[k], vj[k]))) /
                   (1e-6f + kc * kc * (vi[k] + vj[k]) + 2e-5f * ci[k] * ci[k]);
            }
            q[(y - p0) * (size_t)W + x] = s / 3;
          }
        for (int y = p0; y < p1; y++) {
          float *a = &q[(y - p0) * (size_t)W], *b = &h[(y - p0) * (size_t)W];
          for (int x = 0; x < W; x++) {
            float s = 0;
            int c = 0;
            for (int i = max(0, x - 2); i <= min(W - 1, x + 2); i++) {
              s += a[i];
              c++;
            }
            b[x] = s / c;
          }
        }
        for (int y = y0; y < y1; y++) {
          int Y = y + dy;
          if (Y < 0 || Y >= Ht) continue;
          for (int x = 0; x < W; x++) {
            int X = x + dx;
            if (X < 0 || X >= W) continue;
            float s = 0;
            int c = 0;
            for (int j = max(p0, y - 2); j <= min(p1 - 1, y + 2); j++) {
              s += h[(j - p0) * (size_t)W + x];
              c++;
            }
            s /= c;
            size_t i = y * (size_t)W + x, j = Y * (size_t)W + X;
            float w = expf(-max(0.f, s));
            if (w < .01f) continue;
            V dn = Nn[i] - Nn[j], da = A[i] - A[j];
            float z = (D[i] - D[j]) / (.03f * max(D[i], D[j]) + 1e-3f);
            w *= expf(-dot(dn, dn) * 6 - dot(da, da) * 60 - z * z);
            O[i] = O[i] + C[j] * w;
            WS[i] += w;
          }
        }
      }
  });
  }
  for (size_t i = 0; i < n; i++) O[i] = WS[i] > 0 ? O[i] / WS[i] : C[i];
  // guide layers: one ray through each pixel centre, so shapes stay crisp for outlines and flat colour
  vector<V> gA(n), gN(n);
  vector<float> gD(n), gM(n), gO(n), gS(n), gC(n);
  par(Ht, [&](int y) {
    for (int x = 0; x < W; x++) {
      size_t i = y * (size_t)W + x;
      Rng r((uint64_t)i * 104729 + 77);
      float px = (2 * (x + .5f) / W - 1) * th * W / Ht + H.shx, py = (1 - 2 * (y + .5f) / Ht) * th + H.shy;
      V d = norm(w + u * px + v * py), oo = o;
      if (H.ortho > 0) {
        float k = H.ortho * .5f / th;
        oo = o + u * (px * k) + v * (py * k);
        d = w;
      }
      Hit h{1e30f, 0, 0, -1};
      gM[i] = gO[i] = -1;
      gS[i] = gC[i] = 1;
      if (!trace(oo, d, h, false)) continue;
      Sf s = surf(oo, d, h, true);
      gA[i] = s.alb;
      gN[i] = s.n;
      gD[i] = h.t;
      gM[i] = T[h.i].m;
      gO[i] = T[h.i].o;
      V a, b, q = s.p + s.ng * (1e-3f + 1e-5f * len(s.p)), sd = norm(V(H.sun[0], H.sun[1], H.sun[2]));
      if (H.sunc[0] + H.sunc[1] + H.sunc[2] > 0) {
        float nl = dot(s.n, sd);
        Hit z{1e30f, 0, 0, -1};
        gS[i] = nl > 0 && dot(s.ng, sd) > 0 && !trace(q, sd, z, true) ? nl : 0;
      }
      onb(s.n, a, b);
      const int K = H.spp > 0 ? 24 : max(4, H.depth);  // without a light pass, "depth" sets how finely corners are darkened
      float open = 0, reach = H.aosz > 0 ? H.aosz : 1;
      for (int k = 0; k < K; k++) {
        float xi = (k + r.f()) / K, f = 6.2831853f * r.f(), z = sqrtf(xi);
        V e = norm(s.n * sqrtf(1 - xi) + a * (z * cosf(f)) + b * (z * sinf(f)));
        Hit g{reach, 0, 0, -1};
        open += trace(q, e, g, true) ? 0.f : 1.f;
      }
      gC[i] = open / K;
    }
  });
  f = fopen(av[2], "wb");
  int hd[4] = {0x3252444b, W, Ht, 14};  // "KDR2", width, height, channels
  fwrite(hd, 4, 4, f);
  fwrite(O.data(), 12, n, f);
  fwrite(gD.data(), 4, n, f);
  fwrite(gN.data(), 12, n, f);
  fwrite(gA.data(), 12, n, f);
  fwrite(gM.data(), 4, n, f);
  fwrite(gO.data(), 4, n, f);
  fwrite(gS.data(), 4, n, f);
  fwrite(gC.data(), 4, n, f);
  fclose(f);
  fprintf(stderr, "  %d triangles, %dx%d\n", (int)T.size(), W, Ht);
}
