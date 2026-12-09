"""Apply the Holiday Rush Angular route to the pinned official Workbench checkout.
No backend guard, authentication, deployment, or saved layout changes.
"""
from pathlib import Path
import argparse,subprocess,json,shutil
PIN='2e003fbb2f98327d1b5c00f7d922e74fb4e9c4a8'
def apply(repo,workbench):
 source=repo/'integration/workbench-port'
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=workbench,text=True).strip()==PIN,'unexpected Workbench revision'
 app=workbench/'frontend/src/app';target=app/'holiday-rush'
 target.mkdir(exist_ok=False)
 for name in ['holiday-rush.ts','holiday-rush.html','holiday-rush.css','holiday-rush.spec.ts']:shutil.copyfile(source/name,target/name)
 with (target/'snapshot-data.ts').open('w',encoding='utf-8') as out:
  for name,file in [('operations','operations-brief'),('recovery','basket-recovery'),('plan','future-plan')]:
   d=json.loads((repo/'frontend/data'/(file+'.json')).read_text(encoding='utf-8'))
   out.write('export const '+name+' = '+json.dumps(d,ensure_ascii=True,separators=(',',':'))+';\n')
 routes=app/'app.routes.ts';s=routes.read_text(encoding='utf-8')
 anchor="  { path: 'setup', component: SetupGateComponent, canActivate: [setupOnlyWhenBlockedGuard] },"
 assert s.count(anchor)==1
 s=s.replace(anchor,"  { path: 'holiday-rush', loadComponent: () => import('./holiday-rush/holiday-rush').then(m => m.HolidayRushComponent), canActivate: [scoReadyGuard] },\n"+anchor)
 routes.write_text(s,encoding='utf-8')
 page=app/'dashboard/dashboard.html';s=page.read_text(encoding='utf-8');anchor='<div class="db__toolbar">'
 assert s.count(anchor)==1
 page.write_text(s.replace(anchor,anchor+'\n    <a class="db__btn" href="/holiday-rush">Holiday Rush operations</a>'),encoding='utf-8')
 print('Applied guarded Angular route and native dashboard entry link')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('workbench',type=Path);a=p.parse_args();apply(a.repository.resolve(),a.workbench.resolve())
