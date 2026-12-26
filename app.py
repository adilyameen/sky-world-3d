import os, sqlite3, time, secrets
from flask import Flask, request, session, jsonify, render_template, abort
from werkzeug.security import generate_password_hash, check_password_hash
app=Flask(__name__)
app.secret_key=os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Strict',SESSION_COOKIE_SECURE=os.getenv('HTTPS')=='1',MAX_CONTENT_LENGTH=8192)
DB=os.getenv('DB_PATH','skyworld.db')
def db():
 c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row; return c
with db() as c:
 c.execute('CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, password TEXT, coins INTEGER DEFAULT 200, expiry INTEGER DEFAULT 0, banned INTEGER DEFAULT 0, owner INTEGER DEFAULT 0)')
 if os.getenv('OWNER_PASSWORD'):
  c.execute('INSERT OR IGNORE INTO users(name,password,owner) VALUES(?,?,1)',('owner',generate_password_hash(os.environ['OWNER_PASSWORD'])))
@app.get('/')
def home(): return render_template('index.html')
@app.post('/api/<action>')
def api(action):
 if request.headers.get('X-Skyworld')!='1' or not request.is_json: abort(403)
 d=request.get_json(); name=str(d.get('name','')).strip().lower(); pw=str(d.get('password',''))
 with db() as c:
  if action=='register':
   if not name.isalnum() or not 3<=len(name)<=24 or not 10<=len(pw)<=128 or name=='owner': return jsonify(error='Use 3-24 letters/numbers and password of 10+ characters'),400
   try: c.execute('INSERT INTO users(name,password) VALUES(?,?)',(name,generate_password_hash(pw)))
   except sqlite3.IntegrityError: return jsonify(error='Name unavailable'),409
   session.clear(); session['name']=name
  elif action=='login':
   u=c.execute('SELECT * FROM users WHERE name=?',(name,)).fetchone()
   if not u or not check_password_hash(u['password'],pw) or u['banned']: return jsonify(error='Login failed'),403
   session.clear(); session['name']=name
  elif action=='logout': session.clear(); return jsonify(ok=True)
  u=c.execute('SELECT * FROM users WHERE name=?',(session.get('name'),)).fetchone()
  if not u or u['banned']: return jsonify(error='Sign in required'),401
  if action=='buy':
   now=int(time.time()); r=c.execute('UPDATE users SET coins=coins-100, expiry=? WHERE name=? AND coins>=100 AND expiry<=?',(now+60,u['name'],now))
   if not r.rowcount: return jsonify(error='Insufficient coins or pass already active'),400
  elif action=='players':
   if not u['owner']: abort(403)
   return jsonify(players=[dict(x) for x in c.execute('SELECT name,coins,banned,owner FROM users')])
  elif action=='manage':
   if not u['owner']: abort(403)
   if d.get('op') in ('ban','unban'): c.execute('UPDATE users SET banned=? WHERE name=? AND owner=0',(int(d['op']=='ban'),name))
   elif d.get('op')=='grant': c.execute('UPDATE users SET coins=coins+100 WHERE name=?',(name,))
  elif action not in ('register','login','state','buy'): abort(404)
  u=c.execute('SELECT * FROM users WHERE name=?',(u['name'],)).fetchone()
  return jsonify(name=u['name'],coins=u['coins'],remaining=max(0,u['expiry']-int(time.time())),owner=bool(u['owner']))
if __name__=='__main__': app.run(host='127.0.0.1',port=8000)
