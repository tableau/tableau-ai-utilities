"""Synthetic release-profile tests; no installation or external operations."""
from io import BytesIO
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from package_tskill import build, inspect, inspect_bytes, collect, digest, portable_name, validate_members

SKILL=b'---\nname: example\ndescription: "Create an example artifact."\n---\n\nUse only the supplied input.\n'
HERE=Path(__file__).resolve().parent

def archive(entries):
    out=BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in entries:z.writestr(name,data)
    return out.getvalue()

class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.source=self.root/'example';self.source.mkdir()
        (self.source/'SKILL.md').write_bytes(SKILL)
        self.output=self.root/'example.tskill'

    def resource(self,name,data=b'example\n'):
        p=self.source/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);return p

    def test_minimal_package(self):
        r=build(self.source,self.output)
        self.assertEqual(r['files'],['SKILL.md']);self.assertEqual(r['sha256'],digest(self.output.read_bytes()))
        self.assertTrue((self.source/'SKILL.md').exists())

    def test_allowed_resource_types(self):
        for name in ('reference.md','helper.py','fixture.txt'):self.resource('skill-expertise/'+name)
        self.resource('README.md')
        self.assertEqual(build(self.source,self.output)['file_count'],5)

    def test_archive_has_no_wrapper_or_directory_entries(self):
        self.resource('skill-expertise/helper.py');build(self.source,self.output)
        with zipfile.ZipFile(self.output) as z:
            self.assertTrue(all(not i.is_dir() for i in z.infolist()))
            self.assertIn('SKILL.md',z.namelist())

    def test_reproducible_bytes(self):
        self.resource('skill-expertise/b.txt');self.resource('skill-expertise/a.md')
        build(self.source,self.output);other=self.root/'second.tskill';build(self.source,other)
        self.assertEqual(self.output.read_bytes(),other.read_bytes())

    def test_generated_cache_skips_reported(self):
        self.resource('skill-expertise/__pycache__/x.pyc',b'\x00\xff')
        self.resource('skill-expertise/x.pyc',b'\x00\xff')
        r=build(self.source,self.output)
        self.assertEqual(r['file_count'],1)
        self.assertEqual(len(r['skipped_generated_files']),2)

    def test_json_is_not_silently_renamed(self):
        self.resource('skill-expertise/data.json',b'{}')
        with self.assertRaises(ValueError):build(self.source,self.output)
        self.assertFalse(self.output.exists());self.assertTrue((self.source/'skill-expertise/data.json').exists())

    def test_native_policy_is_not_silently_dropped(self):
        self.resource('agents/openai.yaml',b'policy:\n  allow_implicit_invocation: false\n')
        with self.assertRaises(ValueError):build(self.source,self.output)
        self.assertFalse(self.output.exists())

    def test_native_assets_are_preserved_on_rejection(self):
        path=self.resource('assets/logo.png',b'PNG')
        with self.assertRaises(ValueError):build(self.source,self.output)
        self.assertEqual(path.read_bytes(),b'PNG')

    def test_nested_expertise_rejected(self):
        self.resource('skill-expertise/nested/rules.md')
        with self.assertRaises(ValueError):collect(self.source)

    def test_unexpected_root_resource_rejected(self):
        self.resource('LICENSE.txt')
        with self.assertRaises(ValueError):collect(self.source)

    def test_source_is_not_modified(self):
        path=self.resource('skill-expertise/helper.py',b'raise RuntimeError("must not execute")\n')
        before=path.read_bytes();build(self.source,self.output)
        self.assertEqual(path.read_bytes(),before)

    def test_existing_output_protected(self):
        self.output.write_bytes(b'original')
        with self.assertRaises(ValueError):build(self.source,self.output)
        self.assertEqual(self.output.read_bytes(),b'original')

    def test_authorized_same_name_replacement(self):
        self.output.write_bytes(b'old');old=digest(b'old')
        r=build(self.source,self.output,replace=True,expected_sha256=old)
        self.assertEqual(Path(r['output']).name,'example.tskill');inspect(self.output)

    def test_stale_hash_preserves_destination(self):
        self.output.write_bytes(b'new-user-edit')
        with self.assertRaises(ValueError):build(self.source,self.output,True,digest(b'old'))
        self.assertEqual(self.output.read_bytes(),b'new-user-edit')

    def test_replace_requires_hash(self):
        self.output.write_bytes(b'old')
        with self.assertRaises(ValueError):build(self.source,self.output,True)

    def test_disappeared_destination_not_recreated_from_stale_hash(self):
        with self.assertRaises(ValueError):build(self.source,self.output,True,digest(b'old'))
        self.assertFalse(self.output.exists())

    def test_output_cannot_enter_source(self):
        with self.assertRaises(ValueError):build(self.source,self.source/'example.tskill')

    def test_output_extension_preserved(self):
        with self.assertRaises(ValueError):build(self.source,self.root/'example.zip')

    def test_failed_validation_leaves_existing_output(self):
        self.output.write_bytes(b'old');self.resource('skill-expertise/bad.json',b'{}')
        with self.assertRaises(ValueError):build(self.source,self.output,True,digest(b'old'))
        self.assertEqual(self.output.read_bytes(),b'old')

    def test_invalid_encoding(self):
        self.resource('skill-expertise/bad.txt',b'\xff')
        with self.assertRaises(UnicodeDecodeError):build(self.source,self.output)

    def test_missing_entrypoint(self):
        (self.source/'SKILL.md').unlink()
        with self.assertRaises(ValueError):build(self.source,self.output)

    def test_bom_not_host_frontmatter(self):
        (self.source/'SKILL.md').write_bytes(b'\xef\xbb\xbf'+SKILL)
        with self.assertRaises(ValueError):build(self.source,self.output)

    def test_host_validation_remains_separate(self):
        (self.source/'SKILL.md').write_bytes(b'---\nname: ""\ndescription: ""\n---\n')
        r=build(self.source,self.output)
        self.assertIn('host skill validation',r['validation_scope'])

    def test_traversal_absolute_and_windows_names(self):
        for name in ('../SKILL.md','/SKILL.md','C:/SKILL.md','skill-expertise/../a.md','skill-expertise\\a.md','skill-expertise//a.md','skill-expertise/a.txt:stream','skill-expertise/NUL.txt','skill-expertise/x.txt.','skill-expertise/a\x7f.txt'):
            with self.subTest(name=name),self.assertRaises(ValueError):portable_name(name)

    def test_duplicate_archive_members(self):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            data=archive([('SKILL.md',SKILL),('SKILL.md',SKILL)])
        with self.assertRaises(ValueError):inspect_bytes(data)

    def test_case_collisions(self):
        with self.assertRaises(ValueError):inspect_bytes(archive([('SKILL.md',SKILL),('skill-expertise/a.md',b'a'),('skill-expertise/A.md',b'b')]))

    def test_unicode_collisions(self):
        with self.assertRaises(ValueError):validate_members({'SKILL.md':SKILL,'skill-expertise/é.md':b'a','skill-expertise/e\u0301.md':b'b'})

    def test_directory_entries_rejected(self):
        with self.assertRaises(ValueError):inspect_bytes(archive([('SKILL.md',SKILL),('skill-expertise/',b'')]))

    def test_archive_symlink_rejected(self):
        link=zipfile.ZipInfo('skill-expertise/link.txt');link.create_system=3;link.external_attr=(stat.S_IFLNK|0o777)<<16
        with self.assertRaises(ValueError):inspect_bytes(archive([('SKILL.md',SKILL),(link,b'outside')]))

    def test_dos_directory_attribute_rejected(self):
        entry=zipfile.ZipInfo('skill-expertise/directory.txt');entry.create_system=0;entry.external_attr=0x10
        with self.assertRaises(ValueError):inspect_bytes(archive([('SKILL.md',SKILL),(entry,b'')]))

    def test_corrupt_archive_rejected(self):
        with self.assertRaises(zipfile.BadZipFile):inspect_bytes(b'not a zip')

    def test_member_limit(self):
        with patch('package_tskill.MAX_MEMBER',8),self.assertRaises(ValueError):build(self.source,self.output)

    def test_file_count_limit(self):
        self.resource('skill-expertise/a.txt')
        with patch('package_tskill.MAX_FILES',1),self.assertRaises(ValueError):build(self.source,self.output)

    def test_expanded_total_limit(self):
        self.resource('skill-expertise/a.txt',b'x'*100)
        with patch('package_tskill.MAX_TOTAL',len(SKILL)+50),self.assertRaises(ValueError):build(self.source,self.output)

    def test_unreadable_walk_not_silently_ignored(self):
        def fail_walk(*args,**kwargs):
            kwargs['onerror'](PermissionError('unreadable expertise'))
            yield
        with patch('package_tskill.os.walk',fail_walk),self.assertRaises(PermissionError):collect(self.source)

    def test_create_race_preserves_other_writer(self):
        real_link=os.link
        def race(source,target):
            Path(target).write_bytes(b'other writer')
            return real_link(source,target)
        with patch('package_tskill.os.link',race),self.assertRaises(FileExistsError):build(self.source,self.output)
        self.assertEqual(self.output.read_bytes(),b'other writer')
        self.assertFalse(list(self.root.glob('.tskill-*.tmp')))

    def test_replace_failure_preserves_old_and_cleans_temp(self):
        self.output.write_bytes(b'old')
        with patch('package_tskill.os.replace',side_effect=PermissionError('blocked')),self.assertRaises(PermissionError):
            build(self.source,self.output,True,digest(b'old'))
        self.assertEqual(self.output.read_bytes(),b'old')
        self.assertFalse(list(self.root.glob('.tskill-*.tmp')))

    def test_cli_outside_skill_directory(self):
        cmd=[sys.executable,str(HERE/'package_tskill.py'),'build',str(self.source),str(self.output)]
        r=subprocess.run(cmd,cwd=self.root,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['file_count'],1)
        r=subprocess.run([sys.executable,str(HERE/'package_tskill.py'),'check',str(self.output)],cwd=self.root,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)

    def test_cli_error_is_json(self):
        self.output.write_bytes(b'bad archive')
        r=subprocess.run([sys.executable,str(HERE/'package_tskill.py'),'check',str(self.output)],capture_output=True,text=True)
        self.assertEqual(r.returncode,2);json.loads(r.stderr);self.assertNotIn('Traceback',r.stderr)

if __name__ == '__main__':
    unittest.main()
