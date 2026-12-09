import unittest,tempfile,shutil,xml.etree.ElementTree as ET
from pathlib import Path
from package_ipm import build_manifest,verify_manifest
ROOT=Path(__file__).resolve().parent
class PackageTest(unittest.TestCase):
 def test_manifest(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);shutil.copytree(ROOT/'iris',root/'iris');p=build_manifest(root)
   names=verify_manifest(root,p);self.assertEqual(len(names),9)
   self.assertEqual(len(set(names)),len(names))
   self.assertIn('HolidayRush.InventoryAPI.CLS',names)
   self.assertEqual(p.read_bytes(),build_manifest(root).read_bytes())
 def test_ipm_directory_layout(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);shutil.copytree(ROOT/'iris',root/'iris');p=build_manifest(root);m=ET.parse(p).find('.//Module')
   source_root=root/m.findtext('SourcesRoot');self.assertEqual(m.findtext('SourcesRoot'),'ipm-src')
   for resource in m.findall('Resource'):
    name=resource.get('Name')[:-4];parts=name.split('.');dst=source_root/'cls'/Path(*parts[:-1])/(parts[-1]+'.cls')
    self.assertTrue(dst.is_file(),str(dst));self.assertEqual(dst.read_bytes(),(root/'iris'/(name+'.cls')).read_bytes())
   (source_root/'cls'/'HolidayRush'/'InventoryAPI.cls').write_text('drift')
   with self.assertRaises(ValueError):verify_manifest(root,p)
 def test_missing_source(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);shutil.copytree(ROOT/'iris',root/'iris');p=build_manifest(root);(root/'iris'/'HolidayRush.InventoryAPI.cls').unlink()
   with self.assertRaises(ValueError):verify_manifest(root,p)
 def test_unsafe_resource(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);shutil.copytree(ROOT/'iris',root/'iris');p=build_manifest(root);tree=ET.parse(p);ET.SubElement(tree.find('.//Module'),'CSPApplication',{'Url':'/test'});tree.write(p)
   with self.assertRaises(ValueError):verify_manifest(root,p)
if __name__=='__main__':unittest.main()
