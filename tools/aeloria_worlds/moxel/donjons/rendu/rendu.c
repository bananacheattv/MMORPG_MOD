// Rendu local des donjons : lancer de rayons dans la grille de blocs, vrais modeles, lumiere des blocs diffusee.
// rendu SCENE.bin L H VUES.txt DOSSIER     vues : nom x y z lacet tangage fov   (lacet 0 = sud +z, comme en jeu ; y = yeux) ; fov < 0 = orthogonale, |fov| = largeur
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int tex; float u0, v0, u1, v1; int rot; } Face;
typedef struct { float f[3], t[3], m[9], o[3]; Face fc[6]; int sh; } El;
typedef struct { int n, lum, full; El *e; } Mod;
static int X0, Y0, Z0, W, H, D, NM, NT; static uint16_t *G; static uint8_t *T; static Mod *M; static float *L;
#define IDX(x, y, z) (((size_t)(y) * D + (z)) * W + (x))
static int in(int x, int y, int z) { return x >= 0 && y >= 0 && z >= 0 && x < W && y < H && z < D; }
static void light(void) {
  size_t N = (size_t)W * H * D; uint8_t *lv = calloc(N, 1); uint32_t *q = malloc(N * 4 * 4); size_t a = 0, b = 0;
  static uint32_t *bk[16]; static size_t bn[16], bc[16];
  for (size_t i = 0; i < N; i++) { int l = M[G[i]].lum; if (l) { lv[i] = l; if (bn[l] == bc[l]) { bc[l] = bc[l] ? bc[l] * 2 : 4096; bk[l] = realloc(bk[l], bc[l] * 4); } bk[l][bn[l]++] = i; } }
  static const int dx[] = {1, -1, 0, 0, 0, 0}, dy[] = {0, 0, 1, -1, 0, 0}, dz[] = {0, 0, 0, 0, 1, -1};
  for (int l = 15; l > 1; l--) for (size_t k = 0; k < bn[l]; k++) {
    uint32_t i = bk[l][k]; if (lv[i] != l) continue; int y = i / (W * D), z = (i / W) % D, x = i % W;
    for (int d = 0; d < 6; d++) { int nx = x + dx[d], ny = y + dy[d], nz = z + dz[d]; if (!in(nx, ny, nz)) continue; size_t j = IDX(nx, ny, nz); if (M[G[j]].full || lv[j] >= l - 1) continue; lv[j] = l - 1; if (bn[l - 1] == bc[l - 1]) { bc[l - 1] = bc[l - 1] ? bc[l - 1] * 2 : 4096; bk[l - 1] = realloc(bk[l - 1], bc[l - 1] * 4); } bk[l - 1][bn[l - 1]++] = j; }
  }
  L = malloc(N * 4); for (size_t i = 0; i < N; i++) { L[i] = lv[i] / 15.f; } free(lv); free(q);
}
// ambiance du biome du donjon (variable MOOD : ambiance rvb, teinte rvb, brouillard rvb, debut, fin) et formule de lumiere du jeu
static float MOOD[11] = {.05f, .05f, .06f, 1, .85f, .55f, .05f, .05f, .07f, 20, 160};
static void lightmap(float lv, float *c) {
  float b = lv / (4 - 3 * lv) * 1.4f, q = (2 * lv - 1) * (2 * lv - 1) * .9f, m = 0; for (int i = 0; i < 3; i++) { c[i] = MOOD[i] + (MOOD[3 + i] * (1 - q) + q) * b; if (c[i] > 1) c[i] = 1; if (c[i] > m) m = c[i]; }
  if (m > 0) { float k = 1 - m, g = (1 - k * k * k * k) / m; for (int i = 0; i < 3; i++) c[i] = .5f * c[i] + .5f * c[i] * g; }
}
// lumiere douce : moyenne des 4 cellules devant la face, ponderee ; les cellules pleines comptent comme ombre (occlusion)
static float smooth(float px, float py, float pz, const float *n, float *ao) {
  float qx = px + n[0] * .5f - .5f, qy = py + n[1] * .5f - .5f, qz = pz + n[2] * .5f - .5f; int ix = floorf(qx), iy = floorf(qy), iz = floorf(qz); float fx = qx - ix, fy = qy - iy, fz = qz - iz, s = 0, w = 0, oc = 0;
  for (int k = 0; k < 8; k++) { int a = k & 1, b = k >> 1 & 1, c = k >> 2; float g = (a ? fx : 1 - fx) * (b ? fy : 1 - fy) * (c ? fz : 1 - fz); if (g < 1e-4f) continue; int x = ix + a, y = iy + b, z = iz + c; if (!in(x, y, z)) { continue; } size_t i = IDX(x, y, z); if (M[G[i]].full && !M[G[i]].lum) { oc += g; continue; } s += g * L[i]; w += g; }
  float l = w > 0 ? s / w : 0; *ao = 1 - 0.6f * oc; return l;
}
static int elhit(const El *e, const float *o, const float *d, float tmax, float *th, float *uv, int *face) {
  float p[3], v[3]; float q[3] = {o[0] - e->o[0], o[1] - e->o[1], o[2] - e->o[2]};
  for (int i = 0; i < 3; i++) { p[i] = e->m[i * 3] * q[0] + e->m[i * 3 + 1] * q[1] + e->m[i * 3 + 2] * q[2]; v[i] = e->m[i * 3] * d[0] + e->m[i * 3 + 1] * d[1] + e->m[i * 3 + 2] * d[2]; }
  float t0 = -1e9, t1 = 1e9; int f0 = -1, f1 = -1;
  for (int i = 0; i < 3; i++) { if (fabsf(v[i]) < 1e-9f) { if (p[i] < e->f[i] || p[i] > e->t[i]) return 0; continue; } float a = (e->f[i] - p[i]) / v[i], b = (e->t[i] - p[i]) / v[i]; int fa = i * 2, fb = i * 2 + 1; if (a > b) { float t = a; a = b; b = t; int k = fa; fa = fb; fb = k; } if (a > t0) { t0 = a; f0 = fa; } if (b < t1) { t1 = b; f1 = fb; } }
  if (t0 > t1) return 0;
  for (int pass = 0; pass < 2; pass++) { float t = pass ? t1 : t0; int f = pass ? f1 : f0; if (f < 0 || t < 1e-4f || t > tmax || e->fc[f].tex < 0) continue; if (pass && e->t[f / 2] - e->f[f / 2] > .01f && 0) continue;
    float h[3] = {p[0] + v[0] * t, p[1] + v[1] * t, p[2] + v[2] * t}, u, w; int ax = f / 2; float s[3]; for (int i = 0; i < 3; i++) { float z = e->t[i] - e->f[i]; s[i] = z > 1e-5f ? (h[i] - e->f[i]) / z : 0; }
    if (ax == 0) { u = f == 0 ? s[2] : 1 - s[2]; w = 1 - s[1]; } else if (ax == 1) { u = s[0]; w = f == 3 ? s[2] : 1 - s[2]; } else { u = f == 4 ? 1 - s[0] : s[0]; w = 1 - s[1]; }
    const Face *c = &e->fc[f]; for (int r = 0; r < c->rot; r++) { float k = u; u = w; w = 1 - k; }
    float tu = c->u0 + (c->u1 - c->u0) * u, tv = c->v0 + (c->v1 - c->v0) * w; int a = (int)floorf(tu), b = (int)floorf(tv); a = a < 0 ? 0 : a > 15 ? 15 : a; b = b < 0 ? 0 : b > 15 ? 15 : b;
    const uint8_t *px = T + ((size_t)c->tex * 256 + b * 16 + a) * 4; if (px[3] < 20) continue; *th = t; uv[0] = px[0]; uv[1] = px[1]; uv[2] = px[2]; uv[3] = px[3]; *face = f; return 1; }
  return 0;
}
static void trace(float ox, float oy, float oz, float dx, float dy, float dz, float *out, int skipin) {
  float acc[3] = {0, 0, 0}, tr = 1; int x = floorf(ox), y = floorf(oy), z = floorf(oz); float o[3] = {ox, oy, oz}, d[3] = {dx, dy, dz}; int st[3], c[3] = {x, y, z}; float tm[3], td[3];
  for (int i = 0; i < 3; i++) { st[i] = d[i] > 0 ? 1 : -1; td[i] = fabsf(d[i]) < 1e-9f ? 1e9 : fabsf(1 / d[i]); tm[i] = fabsf(d[i]) < 1e-9f ? 1e9 : ((d[i] > 0 ? c[i] + 1 - o[i] : o[i] - c[i]) * td[i]); }
  float tin = 0; int lastwater = -1; int inside = skipin;
  for (int step = 0; step < 900; step++) {
    if (in(c[0], c[1], c[2])) { int id = G[IDX(c[0], c[1], c[2])]; const Mod *m = &M[id];
      if (inside && m->full) goto next; if (inside && !m->full) inside = 0;
      if (m->n) {
        float ro[3] = {(o[0] - c[0]) * 16, (o[1] - c[1]) * 16, (o[2] - c[2]) * 16}, rd[3] = {d[0] * 16, d[1] * 16, d[2] * 16}; float from = 0;
        for (int layer = 0; layer < 6; layer++) { float best = 1e9, bc[4]; int bf = 0, be = -1; for (int k = 0; k < m->n; k++) { float t, uv[4]; int f; float r2[3] = {ro[0] + rd[0] * from, ro[1] + rd[1] * from, ro[2] + rd[2] * from}; if (elhit(&m->e[k], r2, rd, best, &t, uv, &f) && t < best) { best = t; memcpy(bc, uv, 16); bf = f; be = k; } }
          if (be < 0) { lastwater = -1; break; }
          float t = from + best; float a = bc[3] / 255.f; if (a > .95f) a = 1;
          if (a < 1 && lastwater == id) break;
          const El *e = &m->e[be]; float n0[3] = {0, 0, 0}; n0[bf / 2] = bf & 1 ? 1 : -1; float n[3]; for (int i = 0; i < 3; i++) n[i] = e->m[i] * n0[0] + e->m[3 + i] * n0[1] + e->m[6 + i] * n0[2];
          if (n[0] * d[0] + n[1] * d[1] + n[2] * d[2] > 0) for (int i = 0; i < 3; i++) n[i] = -n[i];
          float hx = o[0] + d[0] * t, hy = o[1] + d[1] * t, hz = o[2] + d[2] * t; float sh = e->sh ? (n[1] > .5f ? 1 : n[1] < -.5f ? .5f : fabsf(n[2]) > fabsf(n[0]) ? .8f : .6f) : 1; float ao, li = smooth(hx, hy, hz, n, &ao); if (m->lum > 2 && li < m->lum / 15.f) li = m->lum / 15.f; float lc[3]; lightmap(li, lc);
          float fg = (t - MOOD[9]) / (MOOD[10] - MOOD[9]); fg = fg < 0 ? 0 : fg > 1 ? 1 : fg; for (int i = 0; i < 3; i++) acc[i] += tr * a * (bc[i] * lc[i] * sh * ao * (1 - fg) + 255 * MOOD[6 + i] * fg); tr *= 1 - a; from = t + 2e-3f; if (a < 1) lastwater = id; if (tr < .02f) goto done; }
      } else lastwater = -1;
    } else { if ((c[0] < 0 && st[0] < 0) || (c[1] < 0 && st[1] < 0) || (c[2] < 0 && st[2] < 0) || (c[0] >= W && st[0] > 0) || (c[1] >= H && st[1] > 0) || (c[2] >= D && st[2] > 0)) break; }
  next:; int k = tm[0] < tm[1] ? (tm[0] < tm[2] ? 0 : 2) : (tm[1] < tm[2] ? 1 : 2); c[k] += st[k]; tin = tm[k]; tm[k] += td[k];
  }
done: for (int i = 0; i < 3; i++) out[i] = acc[i] + tr * 255 * MOOD[6 + i]; (void)tin;
}
typedef struct { int w, h, y0, y1, step; float c[7]; uint8_t *px; } Job; static int NEXT; static pthread_mutex_t MU = PTHREAD_MUTEX_INITIALIZER;
static void *run(void *a) { Job *j = a; float yaw = j->c[3] * M_PI / 180, pit = j->c[4] * M_PI / 180, fov = j->c[5];
  float f[3] = {-sinf(yaw) * cosf(pit), -sinf(pit), cosf(yaw) * cosf(pit)}, r[3] = {-cosf(yaw), 0, -sinf(yaw)}, u[3] = {r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]};
  for (;;) { pthread_mutex_lock(&MU); int y = NEXT++; pthread_mutex_unlock(&MU); if (y >= j->h) return 0;
    for (int x = 0; x < j->w; x++) { float c[3] = {0, 0, 0}; int SS = 2; for (int s = 0; s < SS * SS; s++) { float sx = ((x + (s % SS + .5f) / SS) / j->w * 2 - 1), sy = (1 - (y + (s / SS + .5f) / SS) / j->h * 2), o[3] = {j->c[0] - X0, j->c[1] - Y0, j->c[2] - Z0}, d[3], q[3]; float asp = (float)j->w / j->h;
        if (fov < 0) { float k = -fov / 2; for (int i = 0; i < 3; i++) { o[i] += r[i] * sx * k + u[i] * sy * k / asp; d[i] = f[i]; } } else { float k = tanf(fov * M_PI / 360); for (int i = 0; i < 3; i++) d[i] = f[i] + r[i] * sx * k * asp + u[i] * sy * k; float n = sqrtf(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); for (int i = 0; i < 3; i++) d[i] /= n; }
        trace(o[0], o[1], o[2], d[0], d[1], d[2], q, fov < 0); for (int i = 0; i < 3; i++) c[i] += q[i]; }
      for (int i = 0; i < 3; i++) { float v = c[i] / (SS * SS); j->px[(y * j->w + x) * 3 + i] = v > 255 ? 255 : v; } } } }
int main(int ac, char **av) { FILE *f = fopen(av[1], "rb"); int hd[8]; if (!f || fread(hd, 4, 8, f) != 8) return 1; X0 = hd[0]; Y0 = hd[1]; Z0 = hd[2]; W = hd[3]; H = hd[4]; D = hd[5]; NM = hd[6]; NT = hd[7]; size_t N = (size_t)W * H * D, ok = 0;
  G = malloc(N * 2); ok += fread(G, 2, N, f); T = malloc((size_t)NT * 1024); ok += fread(T, 1024, NT, f); M = calloc(NM, sizeof(Mod));
  for (int i = 0; i < NM; i++) { int h3[3]; ok += fread(h3, 4, 3, f); M[i].n = h3[0]; M[i].lum = h3[1]; M[i].full = h3[2]; M[i].e = malloc(sizeof(El) * (h3[0] + 1)); for (int k = 0; k < h3[0]; k++) { El *e = &M[i].e[k]; ok += fread(e->f, 4, 3, f); ok += fread(e->t, 4, 3, f); ok += fread(e->m, 4, 9, f); ok += fread(e->o, 4, 3, f); for (int q = 0; q < 6; q++) { ok += fread(&e->fc[q].tex, 4, 1, f); ok += fread(&e->fc[q].u0, 4, 4, f); ok += fread(&e->fc[q].rot, 4, 1, f); } ok += fread(&e->sh, 4, 1, f); } } fclose(f);
  if (getenv("MOOD")) { char *e = getenv("MOOD"); for (int i = 0; i < 11; i++) MOOD[i] = strtof(e, &e); } light(); int w = atoi(av[2]), h = atoi(av[3]); FILE *v = fopen(av[4], "r"); char line[512], nm[128]; while (fgets(line, 512, v)) { Job j; j.w = w; j.h = h; if (sscanf(line, "%127s %f %f %f %f %f %f", nm, &j.c[0], &j.c[1], &j.c[2], &j.c[3], &j.c[4], &j.c[5]) != 7) continue; j.px = malloc(w * h * 3); NEXT = 0; pthread_t t[4]; for (int i = 0; i < 4; i++) pthread_create(&t[i], 0, run, &j); for (int i = 0; i < 4; i++) pthread_join(t[i], 0); char p[1024]; snprintf(p, 1024, "%s/%s.ppm", av[5], nm); FILE *o = fopen(p, "wb"); fprintf(o, "P6 %d %d 255\n", w, h); fwrite(j.px, 1, w * h * 3, o); fclose(o); free(j.px); } return ok == 0; }
