import json,os,re,sys
from shapely.geometry import shape,mapping,box
from shapely.ops import unary_union,polylabel
from shapely.validation import make_valid
from shapely import set_precision
# Which names count as major empires, and how to label them
RULES=[
 (r'^Egypt$','Egypt',None,-500),(r'^Hittites$','Hittite Empire',None,-1000),
 (r'^Assyria$','Assyria',None,None),(r'^Babylonia$','Babylonia',None,None),
 (r'^Kingdom of David and Solomon$','Kingdom of David & Shlomo',-1000,-1000),
 (r'^Achaemenid Empire$','Persian Empire',None,None),(r'^Empire of Alexander$',"Alexander's Empire",None,None),
 (r'^Ptolemaic Kingdom$','Ptolemaic Egypt',None,None),(r'^Seleucid Kingdom$','Seleucid Empire',None,None),
 (r'^(Rome|Roman Republic)$','Roman Republic',None,None),(r'^(Roman Empire|Rome \(.*\))$','Roman Empire',None,None),
 (r'^Western Roman Empire$','Western Roman Empire',None,None),(r'^Eastern Roman Empire$','Byzantine Empire',None,None),
 (r'^(Carthage|Carthaginian Empire)$','Carthage',None,None),(r'^(Parthia|Parthian Empire)$','Parthian Empire',None,None),
 (r'^Sasanian Empire$','Sasanian Persia',None,None),(r'^Byzantine Empire$','Byzantine Empire',None,None),
 (r'^Umayyad Caliphate$','Umayyad Caliphate',None,None),(r'^Abbasid Caliphate$','Abbasid Caliphate',None,None),
 (r'^Fatimid Caliphate$','Fatimid Caliphate',None,None),(r'^Caliphate of Córdoba$','Caliphate of Córdoba',None,None),
 (r'^(Frankish Kingdom|Carolingian Empire)$','Frankish Empire',None,None),(r'^Holy Roman Empire$','Holy Roman Empire',None,None),
 (r'^Seljuk Empire$','Seljuk Empire',None,None),(r'^(Mongol Empire|Khanate of the Golden Horde|Golden Horde|Ilkhanate)$','Mongol khanates',None,None),
 (r'^Mamluke Sultanate$','Mamluk Sultanate',None,None),(r'^(Ottoman Empire|Ottoman Sultanate)$','Ottoman Empire',None,None),
 (r'^(Poland-Lithuania|Polish–Lithuanian Commonwealth)$','Poland-Lithuania',None,None),
 (r'^Castile$','Castile',None,None),(r'^(Spain|Spanish Habsburg)$','Spain',None,1815),
 (r'^(Russian Empire|Russia)$','Russian Empire',None,1919),(r'^Safavid Empire$','Safavid Persia',None,None),
 (r'^(Austrian Empire|Austria Hungary)$','Austria-Hungary',None,1919),(r'^German Empire$','German Empire',None,None),
 (r'^(United Kingdom.*|British.*)$','British Empire',None,1945),(r'^USSR$','Soviet Union',None,None),(r'^France$','French Empire',1880,1945),(r'^Israel$','Israel',1948,None),
]
RULES=[(re.compile(a),b,c,d) for a,b,c,d in RULES]
def label(n,snapyear):
  for rx,lab,lo,hi in RULES:
    if rx.search(n):
      if lo is not None and snapyear<lo-200: return None
      if hi is not None and snapyear>hi: return None
      return lab,lo
  return None
land=unary_union([make_valid(shape(f['geometry'])) for f in json.load(open('../land.json'))['features']])
BB=box(-30,-5,100,72)
land=land.intersection(BB)
from shapely.geometry import MultiPolygon
land=unary_union([g for g in getattr(land,"geoms",[land]) if g.geom_type in ("Polygon","MultiPolygon")])
coast=land.boundary.buffer(0.06)
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
for f in sorted(os.listdir('repo/geojson')):
  m=re.match(r'world_(bc)?(\d+)\.geojson$',f)
  if not m: continue
  k=(m.group(1) or '')+m.group(2); y=-int(m.group(2)) if m.group(1) else int(m.group(2))
  if y< -2000 or k in ('1871','1872','1873','1878','1879','2012'): continue
  g=json.load(open('repo/geojson/'+f))
  groups={};others=[]
  for x in g['features']:
    p=x['properties']
    if not x.get('geometry'): continue
    n=p.get('SUBJECTO') or p.get('NAME')
    try: s=make_valid(shape(x['geometry'])).buffer(0)
    except Exception: continue
    if s.is_empty or not s.intersects(BB): continue
    L=label(n,y) if n else None
    if L: groups.setdefault(L,[]).append(s)
    else: others.append(s)
  other=unary_union(others) if others else None
  raw={k:unary_union(v).intersection(BB) for k,v in groups.items()}
  feats=[];done=None
  # biggest empires first; each later one only gets land the earlier ones don't hold, so outlines never overlap
  for key in sorted(raw,key=lambda k:-raw[k].area):
    lab,lo=key;geom=raw[key]
    rivals=[raw[k] for k in raw if k!=key]
    block=unary_union(([other] if other is not None else [])+rivals)
    grow=geom.buffer(0.6).intersection(land).difference(block)
    geom=unary_union([geom,grow])
    geom=make_valid(geom.buffer(0.25,join_style=1).buffer(-0.25,join_style=1).simplify(0.025)).buffer(0)
    geom=geom.intersection(land)
    if done is not None: geom=geom.difference(done)
    geom=make_valid(geom.simplify(0.012)).buffer(0)
    if geom.is_empty: continue
    if geom.geom_type=='MultiPolygon': geom=unary_union([p for p in geom.geoms if p.area>0.004])
    elif geom.geom_type=='GeometryCollection': geom=unary_union([p for p in geom.geoms if p.geom_type in('Polygon','MultiPolygon') and p.area>0.004])
    if geom.is_empty or geom.area<1: continue
    done=geom if done is None else unary_union([done,geom])
    geom=set_precision(geom,0.01)
    parts=list(geom.geoms) if geom.geom_type=='MultiPolygon' else [geom]
    big=max(parts,key=lambda p:p.area);pt=polylabel(big,0.05)
    # label angle: follow the long side of the main landmass (in map projection), only for elongated shapes
    import math
    my=lambda la:math.degrees(math.log(math.tan(math.pi/4+math.radians(max(-80,min(80,la)))/2)))
    rr=list(big.minimum_rotated_rectangle.exterior.coords)
    sides=[(rr[i],rr[i+1]) for i in range(4)]
    def L(a,b): return math.hypot(b[0]-a[0],my(b[1])-my(a[1]))
    a,b=max(sides,key=lambda t:L(*t)); s1=L(*max(sides,key=lambda t:L(*t))); s2=L(*min(sides,key=lambda t:L(*t)))
    ang=math.degrees(math.atan2(my(b[1])-my(a[1]),b[0]-a[0]))
    if ang>90: ang-=180
    if ang<-90: ang+=180
    ang=max(-28,min(28,ang)) if s1>1.5*s2 else 0
    # inland edges only: the outline minus the stretches that run along the coast
    edge=geom.boundary.difference(coast)
    edge=edge.simplify(0.01)
    props={'n':lab,'lx':round(pt.x,2),'ly':round(pt.y,2),'a':round(ang,1)}
    if lo: props['from']=lo
    feats.append({'type':'Feature','properties':props,'geometry':mapping(geom)})
    if not edge.is_empty: feats.append({'type':'Feature','properties':{'n':lab,'edge':1,**({'from':lo} if lo else {})},'geometry':mapping(set_precision(edge,0.01))})
  json.dump({'type':'FeatureCollection','features':feats},open(f'{out}/{k}.json','w'),separators=(',',':'))
  print(k,len(feats),[x['properties']['n'] for x in feats])
