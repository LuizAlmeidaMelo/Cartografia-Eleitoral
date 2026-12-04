"""Prepara dados.json para o site 'Relevo do voto' (2º turno por UF, 1989-2026)."""
import sys, json, numpy as np, geopandas as gpd
from shapely.geometry import Point, mapping
SRC, OUT = sys.argv[1], sys.argv[2]
g = gpd.read_file(SRC)
if g.crs is None: g = g.set_crs(4326)
g = g.to_crs(5880); g['geometry'] = g.geometry.make_valid()
g['area_km2'] = g.geometry.area / 1e6
base = g[g.ano == 2026].copy()
ordem = list(base.sigla_uf)

def rnd(o):
    if isinstance(o, (list, tuple)):
        if len(o) == 2 and all(isinstance(v, float) for v in o): return [round(o[0], 3), round(o[1], 3)]
        return [rnd(i) for i in o]
    return o

geo = base[['sigla_uf', 'nome_uf', 'regiao', 'geometry']].copy()
geo['geometry'] = geo.geometry.simplify(6000)
geo = geo.to_crs(4326)
feats = []
for r in geo.itertuples():
    gm = mapping(r.geometry); gm = {'type': gm['type'], 'coordinates': rnd(json.loads(json.dumps(gm['coordinates'])))}
    feats.append({'type': 'Feature', 'properties': {'uf': r.sigla_uf, 'nome': r.nome_uf, 'reg': r.regiao}, 'geometry': gm})
cent = gpd.GeoSeries(base.geometry.representative_point(), crs=5880).to_crs(4326)
centro = {u: [round(p.x, 4), round(p.y, 4)] for u, p in zip(base.sigla_uf, cent)}

def dorling(sub, frac=0.55, iters=600):
    c = sub.geometry.representative_point(); xy0 = np.c_[c.x.values, c.y.values].astype(float)
    w = sub.eleitores.values.astype(float); k = np.sqrt(frac * sub.area_km2.sum() * 1e6 / (np.pi * w.sum()))
    r = k * np.sqrt(w); xy = xy0.copy(); n = len(r)
    for _ in range(iters):
        mv = 0
        for i in range(n):
            for j in range(i + 1, n):
                d = xy[j] - xy[i]; dist = np.hypot(*d) or 1e-6; ov = r[i] + r[j] - dist
                if ov > 0:
                    u = d / dist; wi = r[j] / (r[i] + r[j]); wj = 1 - wi
                    xy[i] -= u * ov * .5 * wi; xy[j] += u * ov * .5 * wj; mv += ov
        xy += (xy0 - xy) * .02
        if mv < 1: break
    return xy, r

anos = {}
for ano in sorted(g.ano.unique()):
    sub = g[g.ano == ano].set_index('sigla_uf').loc[ordem].reset_index()
    xy, r = dorling(sub)
    ll = gpd.GeoSeries([Point(a, b) for a, b in xy], crs=5880).to_crs(4326)
    rows = {}
    for i, q in enumerate(sub.itertuples()):
        rows[q.sigla_uf] = dict(el=int(q.eleitores), va=int(q.votos_validos), vp=int(q.votos_pt), pp=float(q.pct_pt),
                                vd=int(q.votos_adversario), pd=float(q.pct_adversario), m=float(q.margem_pp),
                                s=int(q.margem_votos), ab=float(q.pct_abstencao),
                                dl=[round(ll.iloc[i].x, 4), round(ll.iloc[i].y, 4)], dr=round(float(r[i])))
    pt = sub.margem_pp > 0
    anos[int(ano)] = dict(pt=sub.candidato_pt.iloc[0], adv=sub.adversario.iloc[0], data=str(sub.data.iloc[0])[:10],
                          areaPT=round(100 * sub.area_km2[pt].sum() / sub.area_km2.sum(), 1),
                          eleitPT=round(100 * sub.eleitores[pt].sum() / sub.eleitores.sum(), 1),
                          votPT=round(100 * sub.votos_pt.sum() / sub.votos_validos.sum(), 2),
                          ufsPT=int(pt.sum()), saldo=int(sub.margem_votos.sum()), rows=rows)
json.dump(dict(geo={'type': 'FeatureCollection', 'features': feats}, centro=centro, anos=anos),
          open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
for a, v in anos.items(): print(a, v['pt'], 'x', v['adv'], v['areaPT'], v['eleitPT'], v['votPT'], v['saldo'], v['ufsPT'])
