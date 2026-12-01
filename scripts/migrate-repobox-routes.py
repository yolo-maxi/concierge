"""Validated operator migration for the three existing Concierge path routes.

Default is a dry run. --apply retargets only Ocean:3360 -> RepoBox loopback:3360,
preserving static roots, path stripping, headers and every other app route.
Backups and a receipt are retained privately; any reload failure rolls back.
"""
import pathlib,subprocess,json,copy,os,sys,datetime
P=pathlib.Path
def run(a):
 r=subprocess.run(a,capture_output=True,text=True,timeout=60)
 if r.returncode:raise RuntimeError(a[0]+' failed; configuration was not accepted')
 return r.stdout
def main(apply=False):
 cfg=P('/etc/caddy/Caddyfile');old=cfg.read_text();old_dial='77.42.89.161:3360';new_dial='127.0.0.1:3360';allowed={'repo.box','frontier.repo.box','concierge.repo.box'}
 assert old.count(old_dial)==3,'Unexpected Concierge upstream count; review before migration'
 candidate=cfg.with_name('Caddyfile.concierge-cutover-candidate');candidate.write_text(old.replace(old_dial,new_dial));candidate.chmod(0o644)
 try:
  before=json.loads(run(['caddy','adapt','--config',str(cfg),'--adapter','caddyfile']));after=json.loads(run(['caddy','adapt','--config',str(candidate),'--adapter','caddyfile']));expected=copy.deepcopy(before);changed=[]
  def walk(x,hosts,paths):
   if isinstance(x,dict):
    matches=x.get('match',[])
    if not isinstance(matches,list):matches=[]
    matches=[m for m in matches if isinstance(m,dict)]
    localhosts={h for m in matches for h in m.get('host',[])}
    if localhosts:hosts=localhosts
    localpaths=[p for m in matches for p in m.get('path',[])]
    if localpaths:paths=localpaths
    if x.get('handler')=='reverse_proxy':
     for upstream in x.get('upstreams',[]):
      if upstream.get('dial')==old_dial:
       assert hosts and hosts<=allowed,'Upstream referenced outside reviewed hosts'
       assert '/concierge/*' in paths,'Upstream not constrained to Concierge capability path'
       upstream['dial']=new_dial;changed.append(dict(hosts=sorted(hosts),paths=paths))
    for v in x.values():walk(v,hosts,paths)
   elif isinstance(x,list):
    for v in x:walk(v,hosts,paths)
  walk(expected,set(),[])
  assert len(changed)==3 and {h for x in changed for h in x['hosts']}==allowed
  # The Caddyfile adapter automatically hides its own source filename.
  def normalize(x):
   if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
   if isinstance(x,list):return [normalize(v) for v in x]
   if isinstance(x,str):return x.replace(str(candidate),str(cfg))
   return x
  assert normalize(expected)==normalize(after),'Unexpected non-Concierge configuration change'
  run(['caddy','validate','--config',str(candidate),'--adapter','caddyfile'])
  result=dict(mode='apply' if apply else 'dry-run',changed_routes=changed,other_config_unchanged=True)
  if apply:
   stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');backup=P('/etc/caddy/backups')/('Caddyfile.pre-concierge-move-'+stamp);backup.parent.mkdir(exist_ok=True);backup.write_text(old);backup.chmod(0o600)
   assert cfg.read_text()==old,'Concurrent Caddy edit; refusing overwrite'
   try:
    os.replace(candidate,cfg);run(['systemctl','reload','caddy'])
   except Exception:
    cfg.write_text(old);cfg.chmod(0o644);run(['systemctl','reload','caddy']);raise
   result['backup']=str(backup)
   p=P('/var/lib/vps-migrations/concierge-chatmock-20261130/caddy-result.json');p.write_text(json.dumps(result,indent=2));p.chmod(0o600)
  print(json.dumps(result))
 finally:
  if candidate.exists():candidate.unlink()
if __name__=='__main__':main('--apply' in sys.argv)
