"""Generate an explicit source-only IPM candidate. Does not install or activate anything."""
from pathlib import Path
import xml.etree.ElementTree as ET
import re
CLASSES=('HolidayRush.InventoryAPI','SC.Data.HolidayRushWeatherReading','SC.Workbench.IntegrationHRWeatherV1.Message.HolidayRushWeatherRequest','SC.Workbench.IntegrationHRWeatherV1.DTL.HolidayRushWeatherTransformation','SC.Workbench.IntegrationHRWeatherV1.BP.HolidayRushWeatherProcess','SC.Workbench.IntegrationHRWeatherV1.BS.HolidayRushWeatherService','SC.Workbench.Cube.HolidayRushHumidityV1','SC.Workbench.Cube.HolidayRushInventoryRiskV1','SC.Workbench.Cube.HolidayRushInboundRiskV1')
def build_manifest(root):
 root=Path(root);export=ET.Element('Export',generator='Cache',version='25');doc=ET.SubElement(export,'Document',name='holiday-rush-native.ZPM');m=ET.SubElement(doc,'Module')
 for k,v in [('Name','holiday-rush-native'),('Version','0.1.0'),('Description','Holiday Rush native inventory and analytics extensions for SCO'),('Packaging','module'),('SourcesRoot','ipm-src')]:ET.SubElement(m,k).text=v
 for name in CLASSES:
  parts=name.split('.');dst=root/'ipm-src'/'cls'/Path(*parts[:-1])/(parts[-1]+'.cls')
  src=root/'iris'/(name+'.cls')
  if not src.is_file():raise ValueError('Missing source: '+name)
  dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(src.read_bytes())
  ET.SubElement(m,'Resource',Name=name+'.CLS',Flags='ck')
 ET.indent(export,space='  ');p=root/'module.xml';ET.ElementTree(export).write(p,encoding='utf-8',xml_declaration=True);verify_manifest(root,p);return p
def verify_manifest(root,p):
 m=ET.parse(p).find('./Document/Module')
 if m is None or m.findtext('SourcesRoot')!='ipm-src':raise ValueError('Invalid source root')
 if any(x.tag not in {'Name','Version','Description','Packaging','SourcesRoot','Resource'} for x in m):raise ValueError('Unexpected install action')
 names=[x.get('Name') for x in m.findall('Resource')]
 if names!=[n+'.CLS' for n in CLASSES]:raise ValueError('Unexpected resource set or order')
 for n in CLASSES:
  f=Path(root)/'iris'/(n+'.cls')
  if not f.is_file() or not re.search(r'^Class\s+'+re.escape(n)+r'\s+Extends\b',f.read_text(encoding='utf-8'),re.M):raise ValueError('Missing or inconsistent class: '+n)
  parts=n.split('.');dst=Path(root)/'ipm-src'/'cls'/Path(*parts[:-1])/(parts[-1]+'.cls')
  if not dst.is_file() or dst.read_bytes()!=f.read_bytes():raise ValueError('Missing or drifted IPM resource: '+n)
 return names
if __name__=='__main__':
 root=Path(__file__).resolve().parent;p=build_manifest(root);print('Validated',len(verify_manifest(root,p)),'explicit class resources:',p)
