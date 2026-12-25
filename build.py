# Rebuilds the site from src.html + data.js. Run from this folder: python3 build.py
#   ../index.html       the website: small page that loads the map files beside it (use this online)
#   ../standalone.html  optional: everything in one file, opens with a double-click (for offline/email)
import os,json
s=open('src.html').read().replace('/*@DATA@*/',open('data.js').read())
open('../index.html','w').write(s);print('wrote ../index.html')
emb={f:json.load(open('../'+f)) for f in ['land.json','rivers.json','lakes.json']}
for f in sorted(os.listdir('../borders')): emb['borders/'+f]=json.load(open('../borders/'+f))
i=s.index('<script src="https://cdnjs.cloudflare.com/ajax/libs/d3')
open('../standalone.html','w').write(s[:i]+'<script>window.EMBED='+json.dumps(emb,separators=(',',':'))+'</script>\n'+s[i:]);print('wrote ../standalone.html')
