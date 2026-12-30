// volumetric cosmic environments. mode 1: gas canyon (perspective). mode 2: cosmic foam (equirect patch)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <algorithm>
#include <cstdint>
using namespace std;
struct V {
  float x, y, z;
  V(float a = 0) : x(a), y(a), z(a) {}
  V(float a, float b, float c) : x(a), y(b), z(c) {}
};
#define O(op) \
  static inline V operator op(V a, V b) { return V(a.x op b.x, a.y op b.y, a.z op b.z); }
O(+) O(-) O(*) static inline V operator*(V a, float b) { return a * V(b); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float len(V a) { return sqrtf(dot(a, a)); }
static inline V norm(V a) { return a * (1 / len(a)); }
static inline V mix(V a, V b, float t) { return a * (1 - t) + b * t; }
static inline float cl(float x) { return max(0.f, min(1.f, x)); }
static inline float ss(float a, float b, float x) {
  x = cl((x - a) / (b - a));
  return x * x * (3 - 2 * x);
}
static inline float h3(int x, int y, int z) {
  uint32_t h = x * 374761393u + y * 668265263u + z * 1274126177u;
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
    a *= .52;
  }
  return s / n;
}
static float rid(V p, int o) {
  float s = 0, a = .5, n = 0;
  for (int i = 0; i < o; i++) {
    float v = 1 - fabsf(2 * vn(p) - 1);
    s += a * v * v;
    n += a;
    p = V(p.z * 2.03f + 1.7f, p.x * 2.03f + 9.2f, p.y * 2.03f + 4.1f);
    a *= .52;
  }
  return s / n;
}
const V LP(1.1f, 1.5f, 19.f);
static float canyon(V p, int o) {
  float cx = .55f * sinf(p.z * .30f + .3f) + .30f * sinf(p.y * .55f + p.z * .25f) + p.z * .045f;
  float gap = 1.25f + .035f * p.z + .9f * (vn(V(p.y * .55f + 2.f, p.z * .45f, 3.1f)) - .5f);
  float wall = fabsf(p.x - cx) - gap;
  float fl = -(p.y + 1.9f + .3f * sinf(p.z * .6f));
  float arch = 1.1f - fabsf(p.z - 8.5f) * .9f + (p.y - 3.3f - .25f * (p.x - cx)) * .9f;
  if (p.y > 5.6f) arch -= (p.y - 5.6f) * 1.6f;
  float w = max(wall, max(fl, arch));
  if (w < -1.0f) return 0;
  V q(p.x * 1.25f, p.y * .62f, p.z * 1.05f);
  V wp(fbm(q * .9f, 3), fbm(q * .9f + V(5.2f, 1.3f, 7.7f), 3), fbm(q * .9f + V(2.2f, 8.3f, 1.1f), 3));
  q = q + (wp - V(.5f)) * 2.4f;
  float n = fbm(q * 1.5f, o) * .55f + rid(q * 1.15f + V(3.f), max(2, o - 1)) * .45f;
  float d = min(w, .45f) * .85f + (n - .47f) * 4.2f - 2.4f * (1 - ss(-2.5f, 4.5f, p.z + .5f * fabsf(p.x)));
  return cl(d * 1.5f) * 3.6f;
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
static float worley(V p, float& id, float& f1) {
  int X = floorf(p.x), Y = floorf(p.y), Z = floorf(p.z);
  float a = 9, b = 9;
  id = 0;
  V ca, cb;
  for (int k = -1; k <= 1; k++)
    for (int j = -1; j <= 1; j++)
      for (int i = -1; i <= 1; i++) {
        int x = X + i, y = Y + j, z = Z + k;
        V c(x + .12f + .76f * h3(x, y, z), y + .12f + .76f * h3(x + 91, y + 17, z),
            z + .12f + .76f * h3(x, y + 53, z + 29));
        float d = dot(c - p, c - p);
        if (d < a) {
          b = a;
          cb = ca;
          a = d;
          ca = c;
          id = h3(x + 7, y + 3, z + 5);
        } else if (d < b) {
          b = d;
          cb = c;
        }
      }
  f1 = sqrtf(a);
  V m = (ca + cb) * .5f;
  return fabsf(dot(p - m, norm(cb - ca)));
}
int main(int ac, char** av) {
  if (ac < 5) {
    fprintf(stderr, "usage: volume mode width height out.f32   (mode 1 canyon, 2 cosmic web)\n");
    return 1;
  }
  int mode = atoi(av[1]), W = atoi(av[2]), H = atoi(av[3]);
  vector<V> C((size_t)W * H);
  if (mode == 1) {
    V o(-.55f, -.35f, -5.2f), tg(.05f, .75f, 6.f),
        w = norm(tg - o), u = norm(V(w.z, 0, -w.x)),
        v(w.y * u.z - w.z * u.y, w.z * u.x - w.x * u.z, w.x * u.y - w.y * u.x);
    if (v.y < 0) v = v * -1.f;
    float th = tanf(25 * M_PI / 180);
    par(H, [&](int y) {
      for (int x = 0; x < W; x++) {
        float px = (2 * (x + .5f) / W - 1) * th * W / H, py = (1 - 2 * (y + .5f) / H) * th;
        V d = norm(w + u * px + v * py);
        V c(0);
        V T(1);
        float t = .4f + .09f * h3(x, y, 1);
        float g = dot(d, norm(LP - o));
        t = 4.2f + .06f * h3(x, y, 1);
        while (t < 27) {
          V p = o + d * t;
          float st = .030f + .0052f * t;
          float de = canyon(p, 6);
          if (de > .004f) {
            float r = len(LP - p);
            V l = (LP - p) * (1 / r);
            float od = 0;
            float s = .12f;
            V q = p;
            for (int k = 0; k < 6; k++) {
              q = q + l * s;
              od += canyon(q, 3) * s;
              s *= 1.55f;
              if ((q.z > LP.z)) break;
            }
            float fall = 170.f / (5 + r * r * 1.15f);
            float ph = .35f + 1.1f * powf(max(0.f, dot(d, l)), 6);
            V li = (V(exp(-od * .55f), exp(-od * 1.15f), exp(-od * 1.75f)) * V(1.f, .60f, .36f) * fall * ph);
            li = li + V(.95f, .20f, .27f) * (.10f * fall * exp(-od * .30f));  // rose multiple scatter
            const V l2 = norm(V(-.55f, .75f, -.55f));
            float o2 = 0;
            s = .10f;
            V q2 = p;
            for (int k = 0; k < 5; k++) {
              q2 = q2 + l2 * s;
              o2 += canyon(q2, 4) * s;
              s *= 1.6f;
            }
            li = li + V(.040f, .120f, .150f) * (.95f * exp(-o2 * .95f)) + V(.040f, .016f, .050f) * .35f;
            V a(exp(-de * st * .95f), exp(-de * st * 1.05f), exp(-de * st * 1.15f));
            c = c + T * li * (V(1) - a);
            T = T * a;
            if (max(T.x, max(T.y, T.z)) < .004f) break;
          }
          // thin haze
          {
            float r = len(LP - p);
            float hz = .010f * st * fbm(p * .8f, 3);
            c = c + T * V(1.f, .55f, .33f) * (hz * 120 / (3 + r * r * 1.1f));
          }
          t += st;
        }
        float b = max(0.f, g);
        V bg = V(1.f, .78f, .52f) * (5.5f * powf(b, 420) + 1.5f * powf(b, 60)) +
               V(.95f, .42f, .30f) * (.55f * powf(b, 12)) + V(.05f, .05f, .09f);
        c = c + T * bg;
        C[y * (size_t)W + x] = c;
      }
    });
  } else {
    par(H, [&](int y) {
      for (int x = 0; x < W; x++) {
        float yaw = ((x + .5f) / W - .5f) * 2 * M_PI, pi = ((y + .5f) / H) * M_PI;
        if (fabsf(yaw) > 1.45f || pi < .45f || pi > 2.7f) continue;
        V d(sinf(pi) * sinf(yaw), cosf(pi), sinf(pi) * cosf(yaw));
        V c(0);
        float T = 1;
        float t = .25f + .02f * h3(x, y, 2);
        V o(3.37f, 1.74f, .2f);
        while (t < 6.5f) {
          float st = .011f + .0045f * t;
          V p = (o + d * t) * .36f;
          V q = p + V(fbm(p * 2.6f, 4) - .5f, fbm(p * 2.2f + V(7.f), 4) - .5f,
                      fbm(p * 2.2f + V(3.f, 9.f, 1.f), 4) - .5f) *
                        .26f;
          float id, f1;
          float e = worley(q, id, f1);
          float w = .0065f + .0016f * t;
          float m = exp(-(e * e) / (w * w));
          if (m > .01f) {
            float n = rid(q * 7.f, 6);
            float k = ss(.46f, .92f, n);
            float nod = ss(.62f, .90f, f1);
            float de = m * (.07f + 2.6f * k) * 3.4f * ss(.3f, 1.6f, t);
            V col = mix(V(.05f, .42f, .34f), V(.30f, .95f, .66f), k);
            col = mix(col, V(1.25f, .95f, .50f), nod * .8f);
            col = mix(col, V(.50f, .20f, .60f), ss(1.8f, 5.5f, t) * .62f * (1 - nod));
            float a = 1 - expf(-de * st * 1.15f);
            c = c + col * (T * a * (.16f + .9f * k + 3.2f * nod * k) * expf(-t * .16f));
            T *= 1 - a * .85f;
            if (T < .01f) break;
          }
          c = c + V(.030f, .050f, .075f) * (T * st * .10f);
          t += st;
        }
        c = c + V(.55f, .34f, .60f) * (T * .035f);
        C[y * (size_t)W + x] = c;
      }
    });
  }
  FILE* f = fopen(av[4], "wb");
  fwrite(C.data(), 12, C.size(), f);
  fclose(f);
}
