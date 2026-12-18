"""Prépare un déploiement sans dépôt public : les fichiers texte (et les binaires
modifiés, en base64) vont dans un gist secret ; les binaires inchangés sont relus
depuis le site en ligne. Affiche l'id du gist et le nombre de fichiers."""
import os, sys, json, base64, hashlib, subprocess, urllib.request
DST = '/home/user/originswing-site/public/'
TEXT = {'html', 'css', 'js', 'xml', 'txt', 'svg', 'webmanifest', 'json'}
GIST_FILE = '/home/user/originswing-site/.gist_id'
files, manifest = {}, []
for dp, dn, fn in os.walk(DST):
    for f in fn:
        p = os.path.relpath(os.path.join(dp, f), DST); ext = p.rsplit('.', 1)[-1].lower() if '.' in f else ''
        key = p.replace('/', '~')
        data = open(os.path.join(DST, p), 'rb').read()
        if ext in TEXT or f.startswith('_'):
            files[key] = {'content': data.decode('utf-8')}; manifest.append([p, 'g', key])
            continue
        try:
            live = urllib.request.urlopen('https://originswing.fr/' + p, timeout=30).read()
        except Exception:
            live = b''
        if hashlib.sha1(live).digest() == hashlib.sha1(data).digest():
            manifest.append([p, 'l', p])
        else:
            files[key + '.b64'] = {'content': base64.b64encode(data).decode()}; manifest.append([p, 'b', key + '.b64'])
files['manifest.json'] = {'content': json.dumps(manifest)}
body = json.dumps({'description': 'originswing deploy', 'public': False, 'files': files})
gid = open(GIST_FILE).read().strip() if os.path.exists(GIST_FILE) else ''
if gid:
    # on vide d'abord les fichiers absents pour garder le gist propre
    old = json.loads(subprocess.run(['gh', 'api', f'gists/{gid}'], capture_output=True, text=True).stdout)['files']
    for k in old:
        if k not in files: files[k] = None
    body = json.dumps({'files': files})
    r = subprocess.run(['gh', 'api', '-X', 'PATCH', f'gists/{gid}', '--input', '-'], input=body, capture_output=True, text=True)
else:
    r = subprocess.run(['gh', 'api', '-X', 'POST', 'gists', '--input', '-'], input=body, capture_output=True, text=True)
j = json.loads(r.stdout or '{}')
if 'id' not in j: print(r.stdout[:500], r.stderr[:500]); sys.exit(1)
open(GIST_FILE, 'w').write(j['id'])
print(j['id'], j['owner']['login'], len(manifest), sum(1 for m in manifest if m[1] == 'b'))
