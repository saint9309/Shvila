from pathlib import Path
import io
import os
import sys
import unittest
import tempfile
from contextlib import redirect_stdout
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import shbila as s
from scripts import memoria as m

class TestMemory(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name).resolve()/"Obsidian"
        self.v=m.vault(self.base)

    def test_consent(self):
        m.init(self.v)
        with self.assertRaises(ValueError):
            m.save(self.v,"ideas","Texto sin permiso")
        self.assertEqual(list(m.find(self.v,"texto")),[])

    def test_store_and_recall(self):
        m.init(self.v)
        f=m.save(self.v,"ideas","Paseo junto al río",True)
        m.init(self.v)
        self.assertEqual(list(m.find(self.v,"RÍO")),[f.relative_to(self.v)])
        self.assertIn("Paseo junto al río",f.read_text(encoding="utf8"))

    def test_private(self):
        with self.assertRaises(ValueError):
            m.vault(ROOT/"privado")
        (self.base/".git").mkdir(parents=True)
        with self.assertRaises(ValueError):
            m.vault(self.base)

    def test_existing(self):
        self.v.mkdir(parents=True)
        (self.v/"Nota.md").write_text("anterior")
        with self.assertRaises(ValueError):
            m.init(self.v)

class TestGuards(unittest.TestCase):
    def test_credentials(self):
        for v in ["ghp_"+"x"*35,"sk-"+"x"*30,"password="+"x"*19]:
            with self.assertRaises(s.Stop):
                s.check("README.md",v)

    def test_workflow(self):
        with self.assertRaises(s.Stop):
            s.check("workflows/telegram-referencia.json",'{"active":true}')
        with self.assertRaises(s.Stop):
            s.check("workflows/telegram-referencia.json",'{"active":false,"nodes":[{"credentials":{"example":1}}]}')

    def test_exclusions(self):
        for path in [".env","auth.json","docs/local.db","docs/privado/nota.md","tools/optimizer/data/memoria.md","../README.md"]:
            self.assertFalse(s.allowed(path))

    def test_public(self):
        with patch.object(s,"require_account"),patch.object(s,"run",return_value='{"visibility":"PUBLIC","nameWithOwner":"demo/Shbila"}'):
            with self.assertRaises(s.Stop):
                s.verify("demo")

class TestGit(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir=Path(folder.name).resolve()
        self.a,self.b,self.hub=[self.dir/n for n in ("Equipo A","Equipo B","remoto.bundle")]
        env={"GIT_CONFIG_COUNT":"3","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":os.devnull}
        for i,path in enumerate([self.a,self.b,self.hub]):
            env["GIT_CONFIG_KEY_"+str(i)]="safe.directory"
            env["GIT_CONFIG_VALUE_"+str(i)]=path.as_posix()
        self.enterContext(patch.dict(os.environ,env))
        self.enterContext(patch.object(s,"ROOT",self.dir))
        self.enterContext(redirect_stdout(io.StringIO()))
        s.git("init","-b","main",str(self.a))
        s.ROOT=self.a
        (self.a/"README.md").write_text("v1\n")
        s.git("add","README.md")
        s.git(*s.identity(),"commit","-m","base")
        s.git("remote","add","origin",str(self.hub))
        s.git("bundle","create",str(self.hub),"main")
        s.git("clone","-b","main",str(self.hub),str(self.b))

    def change(self,pc,msg):
        s.ROOT=pc
        (pc/"README.md").write_text(msg+"\n")
        with patch("builtins.input",return_value="GUARDAR"):
            s.save()

    def test_two_pcs(self):
        self.change(self.a,"equipo A")
        s.git("bundle","create",str(self.hub),"main")
        s.ROOT=self.b
        s.advance()
        self.assertEqual((self.b/"README.md").read_text(),"equipo A\n")
        self.change(self.b,"equipo B")
        s.git("bundle","create",str(self.hub),"main")
        s.ROOT=self.a
        s.advance()
        self.assertEqual((self.a/"README.md").read_text(),"equipo B\n")

    def test_divergence(self):
        self.change(self.a,"primero")
        s.git("bundle","create",str(self.hub),"main")
        self.change(self.b,"segundo")
        with self.assertRaises(s.Stop):
            s.advance()
        self.assertEqual((self.b/"README.md").read_text(),"segundo\n")
        self.assertEqual((self.a/"README.md").read_text(),"primero\n")

    def test_local_edits(self):
        (self.a/"README.md").write_text("en curso")
        with self.assertRaises(s.Stop):
            s.advance()

    def test_reject_unknown_remote(self):
        with self.assertRaises(s.Stop):
            s.validate_remote()

    def test_save_declined(self):
        (self.a/"README.md").write_text("cambio")
        with self.assertRaises(s.Stop),patch("builtins.input",return_value="NO"):
            s.save()
        self.assertEqual(s.git("diff","--cached"),"")
