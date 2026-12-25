# Rebuilds ../index.html from src.html + data.js (run from this folder: python3 build.py)
s=open('src.html').read().replace('/*@DATA@*/',open('data.js').read())
open('../index.html','w').write(s)
print('wrote ../index.html')
