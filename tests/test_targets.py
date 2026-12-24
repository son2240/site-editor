"""Deploy targets: settings, secret storage, folder pipeline with backup + rollback, FTP and SFTP transports."""
import ftplib
import os
import shutil
import tempfile
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import _env  # noqa: F401
import credstore
import deploy
import targets


def make_site():
    site = Path(tempfile.mkdtemp(prefix="tgt-site-"))
    (site / "index.html").write_text("<h1>v1</h1>\n", encoding="utf-8")
    (site / "assets").mkdir()
    (site / "assets" / "app.css").write_text("h1{}\n", encoding="utf-8")
    (site / ".git").mkdir()          # ignored by the file pipeline
    (site / ".git" / "config").write_text("x", encoding="utf-8")
    return site


class Settings(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(credstore.HOME, ignore_errors=True)
        self.site = make_site()

    def test_password_goes_to_secret_store_not_settings(self):
        t = targets.save(self.site, {"type": "ftp", "name": "host", "host": "ftp.example.com", "user": "me",
                                     "remote_path": "/www", "site_url": "https://example.com"}, password="s3cret-pw")
        raw = (credstore.HOME / "targets.json").read_text(encoding="utf-8")
        self.assertNotIn("s3cret-pw", raw)
        self.assertTrue(t["has_password"])
        self.assertNotIn("password", t)
        self.assertEqual(credstore.get_secret(f"target:{t['id']}"), "s3cret-pw")
        self.assertEqual(t["site_url"], "https://example.com/")
        targets.delete(t["id"])
        self.assertIsNone(credstore.get_secret(f"target:{t['id']}"))

    @unittest.skipIf(os.name == "nt", "POSIX file modes")
    def test_secret_file_and_tool_folder_are_private(self):
        credstore.HOME.mkdir(parents=True, exist_ok=True)
        os.chmod(credstore.HOME, 0o755)
        credstore.set_secret("target:x", "pw")  # the file backend (the tests turn keyring off)
        self.assertEqual(os.stat(credstore.HOME / "secrets.json").st_mode & 0o777, 0o600)
        self.assertEqual(os.stat(credstore.HOME).st_mode & 0o777, 0o700)  # tightened, also when it existed
        self.assertEqual([p.name for p in credstore.HOME.iterdir()], ["secrets.json"])  # no temp file left

    def test_validation(self):
        bad = [{"type": "ftp", "host": "bad host", "user": "me"},
               {"type": "sftp", "host": "h", "user": "me", "auth": "key", "key_file": "/no/such/key"},
               {"type": "ftp", "host": "h", "user": "me", "remote_path": "/www/../etc"},
               {"type": "folder", "folder": str(self.site / "inside")},
               {"type": "folder", "folder": "x", "site_url": "ftp://nope"},
               {"type": "sftp", "host": "h", "user": "-oProxyCommand=x", "auth": "password"},  # would read as an option
               {"type": "sftp", "host": "-oProxyCommand=x", "user": "me", "auth": "password"},
               {"type": "ftp", "host": "h", "user": "me", "port": 70000},
               {"type": "ftp", "host": "h", "user": "me", "remote_path": "/www\nrm /x"},
               {"type": "rsync"}]
        for b in bad:
            with self.assertRaises(targets.TargetError, msg=str(b)):
                targets.save(self.site, b)


class FolderPipeline(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(credstore.HOME, ignore_errors=True)
        self.site = make_site()
        self.dest = Path(tempfile.mkdtemp(prefix="tgt-dest-"))
        (self.dest / "index.html").write_text("<h1>old server copy</h1>\n", encoding="utf-8")
        (self.dest / "keep.txt").write_text("not ours\n", encoding="utf-8")
        self.t = targets.get(targets.save(self.site, {"type": "folder", "folder": str(self.dest)})["id"])

    def deploy(self):
        r = targets.review(self.t)
        return targets.run_deploy(self.t, "msg", r["change_id"], log=lambda s: None)

    def test_first_deploy_backs_up_existing_server_files(self):
        r = targets.review(self.t)
        self.assertTrue(r["first_deploy"])
        self.assertEqual([f["path"] for f in r["files"]], ["assets/app.css", "index.html"])  # .git ignored
        self.deploy()
        self.assertEqual((self.dest / "index.html").read_text(encoding="utf-8"), "<h1>v1</h1>\n")
        self.assertTrue((self.dest / "keep.txt").exists())  # files we never deployed are left alone
        self.assertEqual(targets.review(self.t)["files"], [])

    def test_every_uploaded_file_is_checked_on_the_live_site(self):
        for i in range(12):
            (self.site / f"p{i:02}.html").write_text(f"page {i}\n", encoding="utf-8")
        t = dict(self.t, site_url="http://site.invalid/")
        r = targets.review(t)
        with mock.patch.object(deploy, "same_bytes", return_value=True) as fetched:
            out = targets.run_deploy(t, "msg", r["change_id"], log=lambda s: None)
        self.assertTrue(out["ok"])
        self.assertEqual([v["path"] for v in out["verified"]], [f["path"] for f in r["files"]])
        self.assertEqual(fetched.call_count, 14)

    def test_second_deploy_shows_a_diff_and_rollback_restores(self):
        self.deploy()
        (self.site / "index.html").write_text("<h1>v2</h1>\n", encoding="utf-8")
        (self.site / "new.html").write_text("new\n", encoding="utf-8")
        (self.site / "assets" / "app.css").unlink()
        r = targets.review(self.t)
        self.assertEqual({f["path"]: f["status"] for f in r["files"]},
                         {"index.html": "modified", "new.html": "added", "assets/app.css": "deleted"})
        self.assertIn("-<h1>v1</h1>", r["diff"])
        self.assertIn("+<h1>v2</h1>", r["diff"])
        self.assertTrue(r["can_rollback"])
        self.deploy()
        self.assertFalse((self.dest / "assets" / "app.css").exists())
        targets.rollback(self.t, log=lambda s: None)
        self.assertEqual((self.dest / "index.html").read_text(encoding="utf-8"), "<h1>v1</h1>\n")
        self.assertFalse((self.dest / "new.html").exists())
        self.assertTrue((self.dest / "assets" / "app.css").exists())
        # one step only: the next rollback undoes the first deploy, then nothing is left
        targets.rollback(self.t, log=lambda s: None)
        self.assertEqual((self.dest / "index.html").read_text(encoding="utf-8"), "<h1>old server copy</h1>\n")
        with self.assertRaises(targets.TargetError):
            targets.rollback(self.t, log=lambda s: None)

    def test_a_new_file_never_replaces_a_server_file_without_a_backup(self):
        self.deploy()
        (self.site / "keep.txt").write_text("ours now\n", encoding="utf-8")  # the server has its own keep.txt
        self.deploy()
        self.assertEqual((self.dest / "keep.txt").read_text(encoding="utf-8"), "ours now\n")
        targets.rollback(self.t, log=lambda s: None)
        self.assertEqual((self.dest / "keep.txt").read_text(encoding="utf-8"), "not ours\n")
        self.assertEqual([f["path"] for f in targets.review(self.t)["files"]], ["keep.txt"])  # still to publish

    def test_reviewed_change_is_enforced_and_secrets_block(self):
        r = targets.review(self.t)
        (self.site / "index.html").write_text("<h1>changed after review</h1>\n", encoding="utf-8")
        with self.assertRaises(targets.TargetError):
            targets.run_deploy(self.t, "", r["change_id"], log=lambda s: None)
        fake = "sk-" + "ant-abcdefghijklmnopqrstuvwxyz0123"  # built at run time: no key-shaped text in the source
        (self.site / "leak.txt").write_text(f"key {fake}\n", encoding="utf-8")
        r = targets.review(self.t)
        self.assertEqual([s["kind"] for s in r["secrets"]], ["openai/anthropic key"])
        with self.assertRaises(targets.TargetError):
            targets.run_deploy(self.t, "", r["change_id"], log=lambda s: None)


class _Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class LiveCheck(unittest.TestCase):
    def setUp(self):
        self.www = Path(tempfile.mkdtemp(prefix="tgt-www-"))
        srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Quiet, directory=str(self.www)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.url = f"http://127.0.0.1:{srv.server_address[1]}/"

    def test_names_with_spaces_and_korean_letters_are_checked(self):
        for name in ("a b.html", "메뉴.html"):
            (self.www / name).write_text(name, encoding="utf-8")
        out = targets.verify_urls(self.url, self.www, ["a b.html", "메뉴.html"], log=lambda s: None, wait_sec=0)
        self.assertEqual([v["match"] for v in out], [True, True])  # each one checked, even with no time left
        self.assertEqual(out[0]["url"], self.url + "a%20b.html")

    def test_a_stale_file_is_reported_wherever_it_is_in_the_list(self):
        site, names = make_site(), [f"p{i:02}.html" for i in range(12)]
        for name in names:
            (site / name).write_text(name, encoding="utf-8")
            (self.www / name).write_text(name, encoding="utf-8")
        (self.www / names[-1]).write_text("the old page", encoding="utf-8")
        shutil.rmtree(site / ".git")  # make_site() puts a stand-in there
        deploy.git(site, "init", "-q")
        deploy.git(site, "add", "-A")
        deploy.git(site, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "x")
        sha = deploy.git(site, "rev-parse", "HEAD").strip()
        for out in (targets.verify_urls(self.url, site, names, log=lambda s: None, wait_sec=0),
                    deploy.verify_live(site, self.url, sha, names, lambda s: None, wait_sec=0)):
            self.assertEqual([v["path"] for v in out], names)  # in order, none left out
            self.assertEqual([v["path"] for v in out if not v["match"]], names[-1:])


class FakeFTP:
    """Just enough of ftplib.FTP for the transport."""
    def __init__(self, t):
        self.files, self.dirs, self.log = {}, {"/"}, []

    def connect(self, host, port): self.log.append(("connect", host, port))
    def login(self, user, pw): self.log.append(("login", user, bool(pw)))
    def set_pasv(self, v): pass
    def quit(self): pass
    def close(self): pass
    def pwd(self): return "/"

    def mkd(self, d):
        if d in self.dirs:
            raise ftplib.error_perm("550 exists")
        self.dirs.add(d)

    def storbinary(self, cmd, f): self.files[cmd[5:]] = f.read()

    def retrbinary(self, cmd, cb):
        p = cmd[5:]
        if p not in self.files:
            raise ftplib.error_perm("550 not found")
        cb(self.files[p])

    def delete(self, p): self.files.pop(p, None)


class Transports(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(credstore.HOME, ignore_errors=True)
        self.site = make_site()

    def test_ftp_transport(self):
        t = targets.get(targets.save(self.site, {"type": "ftp", "host": "ftp.example.com", "user": "me", "remote_path": "/www"},
                                     password="pw")["id"])
        fake = FakeFTP(t)
        with targets.FtpTransport(t, ftp_factory=lambda _: fake) as tr:
            tr.put(self.site / "assets" / "app.css", "assets/app.css")
            self.assertFalse(tr.get("missing.html", self.site / "x.tmp"))
            self.assertTrue(tr.get("assets/app.css", self.site / "back.tmp"))
            tr.delete("assets/app.css")
        self.assertIn(("login", "me", True), fake.log)
        self.assertIn("/www/assets", fake.dirs)
        self.assertEqual(fake.files, {})

    def test_ftp_relative_remote_path_stays_relative(self):
        t = targets.get(targets.save(self.site, {"type": "ftp", "host": "ftp.example.com", "user": "me",
                                                 "remote_path": "public_html"})["id"])
        fake = FakeFTP(t)
        with targets.FtpTransport(t, ftp_factory=lambda _: fake) as tr:
            tr.put(self.site / "assets" / "app.css", "assets/app.css")
        self.assertEqual(fake.dirs, {"/", "public_html", "public_html/assets"})  # not /public_html at the root
        self.assertEqual(list(fake.files), ["public_html/assets/app.css"])

    def test_sftp_commands_never_contain_the_password(self):
        t = targets.get(targets.save(self.site, {"type": "sftp", "host": "example.com", "port": 2222, "user": "me",
                                                 "remote_path": "/srv/site", "auth": "password"}, password="pw-123")["id"])
        calls = []

        def runner(cmd, input=None, env=None, **kw):
            calls.append((cmd, input, env))
            class P:  # noqa: D401 - tiny stand-in for CompletedProcess
                returncode, stdout, stderr = 0, "/srv/site\n", ""
            return P()

        with targets.SftpTransport(t, runner=runner) as tr:
            tr.put(self.site / "index.html", "a/b/index.html")
            tr.delete("old.html")
        cmd, batch, env = calls[-1]
        self.assertEqual(cmd[-3:], ["-b", "-", "me@example.com"])  # batch mode: a failing command stops it
        self.assertLess(cmd.index("BatchMode=no"), cmd.index("-b"))  # ssh keeps the first value; -b adds "yes"
        self.assertIn("2222", cmd)
        self.assertNotIn("pw-123", " ".join(cmd) + batch)
        self.assertEqual(env["SITE_EDITOR_SECRET"], f"target:{t['id']}")
        if os.name != "nt":  # OpenSSH needs an executable helper; it runs askpass.py with this Python
            self.assertTrue(os.access(env["SSH_ASKPASS"], os.X_OK))
        self.assertIn('-mkdir "/srv/site/a"', batch)
        self.assertIn('put "', batch)
        self.assertIn('-rm "/srv/site/old.html"', batch)

    def sftp(self, remote="/srv/site", **extra):
        data = {"type": "sftp", "host": "example.com", "user": "me", "remote_path": remote, "auth": "password"}
        data.update(extra)
        return targets.get(targets.save(self.site, data, password=extra.pop("password", "pw"))["id"])

    @staticmethod
    def runner(code=0, stderr="", calls=None, make=()):
        def run(cmd, input=None, env=None, **kw):
            if calls is not None:
                calls.append(input)
            for p in make:  # files the fake server "sends"
                Path(p).write_text("from server", encoding="utf-8")
            class P:  # noqa: D401 - tiny stand-in for CompletedProcess
                returncode, stdout = code, ""
            P.stderr = stderr
            return P()
        return run

    def test_sftp_success_is_the_exit_status_not_stderr_words(self):
        t = self.sftp()
        # "-mkdir" of a folder that exists prints "Failure" but must not fail the deploy
        ok = self.runner(0, 'remote mkdir "/srv": Failure\nremote mkdir "/srv/site": Failure\n')
        with targets.SftpTransport(t, runner=ok) as tr:
            tr.put(self.site / "index.html", "index.html")
        bad = self.runner(1, 'remote open("/srv/site/index.html"): Permission denied\n')
        with self.assertRaises(targets.TargetError) as cm:
            with targets.SftpTransport(t, runner=bad) as tr:
                tr.put(self.site / "index.html", "index.html")
        self.assertIn("Permission denied", str(cm.exception))

    def test_sftp_backup_is_one_session_and_an_unreachable_server_raises(self):
        t = self.sftp()
        back = Path(tempfile.mkdtemp(prefix="tgt-back-"))
        items = [("index.html", back / "index.html"), ("assets/app.css", back / "assets" / "app.css")]
        calls = []
        got = targets.SftpTransport(t, runner=self.runner(0, calls=calls, make=[back / "index.html"])).get_many(items)
        self.assertEqual(got, {"index.html"})  # the server had only this one
        self.assertEqual(len(calls), 1)
        self.assertIn('-get "/srv/site/assets/app.css"', calls[0])
        down = self.runner(255, "ssh: connect to host example.com port 22: Connection refused\n")
        with self.assertRaises(targets.TargetError):  # never "the server has none of these files"
            targets.SftpTransport(t, runner=down).get_many(items)

    def test_sftp_relative_remote_path_makes_every_folder(self):
        calls = []
        with targets.SftpTransport(self.sftp(remote="www"), runner=self.runner(0, calls=calls)) as tr:
            tr.put(self.site / "index.html", "a/index.html")
        self.assertIn('-mkdir "www"\n-mkdir "www/a"\nput ', calls[-1])

    def test_sftp_key_with_a_passphrase_uses_askpass(self):
        key = self.site / "id_test"
        key.write_text("dummy", encoding="utf-8")
        t = targets.get(targets.save(self.site, {"type": "sftp", "host": "example.com", "user": "me", "remote_path": "/srv",
                                                 "auth": "key", "key_file": str(key)}, password="key-pass")["id"])
        cmd, env = targets.SftpTransport(t).command()
        self.assertIn(str(key), cmd)
        self.assertLess(cmd.index("BatchMode=no"), cmd.index("-b"))
        self.assertEqual(env["SITE_EDITOR_SECRET"], f"target:{t['id']}")
        self.assertNotIn("key-pass", " ".join(cmd))

    def test_names_with_line_breaks_are_never_sent(self):
        tr = targets.SftpTransport(self.sftp())
        with self.assertRaises(targets.TargetError):  # a line break would start a second sftp command
            tr.delete("x.html\nput /home/me/.ssh/id_ed25519 /srv/site/key.txt")
        if os.name != "nt":  # Windows does not allow such names at all
            (self.site / "evil\nname.html").write_text("x", encoding="utf-8")
            with self.assertRaises(targets.TargetError):
                targets.local_files(self.site)

    def test_sftp_key_auth_uses_batch_mode(self):
        key = self.site / "id_test"
        key.write_text("dummy", encoding="utf-8")
        t = targets.get(targets.save(self.site, {"type": "sftp", "host": "example.com", "user": "me",
                                                 "remote_path": "/srv", "auth": "key", "key_file": str(key)})["id"])
        cmd, env = targets.SftpTransport(t).command()
        self.assertIn("BatchMode=yes", cmd)
        self.assertIn(str(key), cmd)
        self.assertNotIn("SSH_ASKPASS", {k for k in env if k == "SSH_ASKPASS" and env[k] != __import__("os").environ.get(k)})


if __name__ == "__main__":
    unittest.main()
