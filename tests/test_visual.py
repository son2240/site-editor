"""Visual editing: HTML source mapping, CSS rules, unified save, design preview route, the in-page bridge."""
import json
import shutil
import tempfile
import threading
import time
import unittest
from pathlib import Path

import _env  # noqa: F401
import credstore
import editor
import htmlmap
import launcher
import projects
import styles

PAGE = """<!doctype html>
<html><head>
  <meta charset="utf-8"><title>Demo</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header id="top"><h1 class="title">Hello <em>world</em></h1></header>
  <main>
    <section id="a"><p>First</p></section>
    <section id="b"><p>Second</p></section>
  </main>
  <script>var x = "<p>not an element</p>";</script>
</body></html>
"""


def ids(text):
    return {text[n.start:n.start_end]: n.id for n in htmlmap.parse(text)}


class HtmlMap(unittest.TestCase):
    def test_instrument_round_trip_is_exact(self):
        inst = htmlmap.instrument(PAGE)
        self.assertIn('data-se-id="0"', inst)
        self.assertEqual(htmlmap.strip_ids(inst), PAGE)

    def test_script_content_is_not_parsed_as_elements(self):
        tags = [n.tag for n in htmlmap.parse(PAGE)]
        self.assertEqual(tags.count("p"), 2)

    def test_inner_edit_touches_only_that_element(self):
        h1 = next(n for n in htmlmap.parse(PAGE) if n.tag == "h1")
        out = htmlmap.apply(PAGE, [{"op": "inner", "id": h1.id, "html": 'Hi <span style="font-size:2rem">there</span>'}])
        self.assertEqual(out, PAGE.replace("Hello <em>world</em>", 'Hi <span style="font-size:2rem">there</span>'))

    def test_move_keeps_lines_tidy(self):
        nodes = htmlmap.parse(PAGE)
        a = next(n for n in nodes if 'id="a"' in PAGE[n.start:n.start_end])
        b = next(n for n in nodes if 'id="b"' in PAGE[n.start:n.start_end])
        out = htmlmap.apply(PAGE, [{"op": "move", "id": b.id, "target": a.id, "where": "before"}])
        self.assertIn('<main>\n    <section id="b"><p>Second</p></section>\n    <section id="a"><p>First</p></section>\n  </main>', out)

    def test_sequential_edits_follow_moved_elements(self):
        nodes = htmlmap.parse(PAGE)
        a = next(n for n in nodes if 'id="a"' in PAGE[n.start:n.start_end])
        b = next(n for n in nodes if 'id="b"' in PAGE[n.start:n.start_end])
        pa = a.children[0]
        out = htmlmap.apply(PAGE, [{"op": "move", "id": a.id, "target": b.id, "where": "after"},
                                   {"op": "inner", "id": pa, "html": "First (edited)"}])
        self.assertLess(out.index("Second"), out.index("First (edited)"))

    def test_rejects_scripts_and_bad_moves(self):
        h1 = next(n for n in htmlmap.parse(PAGE) if n.tag == "h1")
        with self.assertRaises(htmlmap.EditError):
            htmlmap.apply(PAGE, [{"op": "inner", "id": h1.id, "html": "<img src=x onerror=alert(1)>"}])
        with self.assertRaises(htmlmap.EditError):
            htmlmap.apply(PAGE, [{"op": "move", "id": h1.id, "target": 99999}])
        with self.assertRaises(htmlmap.EditError):  # not siblings
            htmlmap.apply(PAGE, [{"op": "move", "id": h1.id, "target": h1.id + 3}])

    def test_windows_line_endings_are_kept(self):
        crlf = PAGE.replace("\n", "\r\n")
        nodes = htmlmap.parse(crlf)
        a = next(n for n in nodes if 'id="a"' in crlf[n.start:n.start_end])
        b = next(n for n in nodes if 'id="b"' in crlf[n.start:n.start_end])
        moved = htmlmap.apply(crlf, [{"op": "move", "id": b.id, "target": a.id, "where": "before"}])
        self.assertEqual(moved, htmlmap.apply(PAGE, [{"op": "move", "id": b.id, "target": a.id, "where": "before"}])
                         .replace("\n", "\r\n"))  # same result, every line still ends in CRLF

    def test_snippet_goes_after_doctype_when_head_end_is_missing(self):
        self.assertEqual(htmlmap.inject_head("<!doctype html><title>x</title><p>hi", "<S>"),
                         "<!doctype html><S><title>x</title><p>hi")  # before the doctype = quirks mode
        self.assertEqual(htmlmap.inject_head("<html><head><title>x</title><body><p>hi", "<S>"),
                         "<html><head><title>x</title><S><body><p>hi")

    def test_implied_end_tags(self):
        src = "<body><ul><li>a<li>b</ul></body>"
        self.assertEqual(htmlmap.apply(src, [{"op": "inner", "id": 1, "html": "A"}]), "<body><ul><li>A<li>b</ul></body>")


class Styles(unittest.TestCase):
    RULES = [{"selector": "#top h1.title", "media": "", "props": {"font-size": "2.5rem", "font-family": "'Gowun Dodum', sans-serif"}},
             {"selector": "#a", "media": "mobile", "props": {"padding-top": "1rem", "width": "100%"}}]

    def test_render_parse_round_trip_and_font_import(self):
        css = styles.render(self.RULES)
        self.assertIn("fonts.googleapis.com", css)
        self.assertIn("@media (max-width: 720px)", css)
        self.assertEqual(styles.parse(css), self.RULES)

    def test_font_import_with_semicolons_parses_back(self):
        rules = [{"selector": "#headline", "media": "", "props": {"font-family": "'IBM Plex Sans KR', sans-serif"}}]
        css = styles.render(rules)
        self.assertIn("wght@400;500;700", css)
        self.assertEqual(styles.parse(css), rules)

    def test_validation(self):
        for bad in ([{"selector": "#a", "props": {"position": "fixed"}}],
                    [{"selector": "#a", "props": {"color": "red; } body { display:none"}}],
                    [{"selector": "</style><script>", "props": {"color": "red"}}],
                    [{"selector": "#a", "props": {"background": "url(javascript:alert(1))"}}]):
            with self.assertRaises(styles.StyleError):
                styles.validate(bad)

    def test_warnings_for_fixed_sizes(self):
        w = styles.warnings([{"selector": "#a", "media": "", "props": {"width": "900px", "height": "300px"}}])
        self.assertEqual(len(w), 2)
        self.assertEqual(styles.warnings(self.RULES), [])

    def test_generated_file_names_the_public_project(self):
        css = styles.render(self.RULES)
        self.assertTrue(css.startswith("/* site-editor.css: written by the site editor (https://github.com/son2240/site-editor).\n"))
        self.assertNotIn("projects/", css)  # no local folder names in files written into people's sites

    def test_link_is_added_once(self):
        once = styles.ensure_link(PAGE)
        self.assertEqual(styles.ensure_link(once), once)
        self.assertLess(once.index("style.css"), once.index(styles.FILE))  # last in <head>: editor rules win

    def test_link_in_pages_without_a_head_end_tag(self):
        self.assertEqual(styles.ensure_link("<!doctype html><title>x</title><body><p>hi"),
                         f"<!doctype html><title>x</title>  {styles.LINK}\n<body><p>hi")
        self.assertTrue(styles.ensure_link("<!doctype html><title>x</title><p>hi").startswith("<!doctype html>"))
        verification = "google-site-verification: google0123456789abcdef.html"
        self.assertEqual(styles.ensure_link(verification), verification)  # not a page: never touched
        crlf = PAGE.replace("\n", "\r\n")
        self.assertIn(f"{styles.LINK}\r\n</head>", styles.ensure_link(crlf))

    def test_link_path_is_relative_to_the_page(self):
        sub = styles.ensure_link(PAGE, "../site-editor.css")
        self.assertIn('<link rel="stylesheet" href="../site-editor.css" data-site-editor>', sub)
        self.assertEqual(styles.ensure_link(styles.ensure_link(PAGE), "../site-editor.css"), sub)  # an old link is fixed


class SaveAll(unittest.TestCase):
    def setUp(self):
        self.site = Path(tempfile.mkdtemp(prefix="visual-test-"))
        (self.site / "index.html").write_text(PAGE, encoding="utf-8")
        (self.site / "about.html").write_text(PAGE.replace("Demo", "About"), encoding="utf-8")
        self.ed = editor.Editor(self.site, history_dir=self.site.parent / (self.site.name + "-hist"))

    def test_plan_and_save_rules_and_html(self):
        h1 = next(n for n in htmlmap.parse(PAGE) if n.tag == "h1")
        body = {"rules": Styles.RULES, "page": "index.html",
                "html_edits": [{"op": "inner", "id": h1.id, "html": "New title"}]}
        diff = self.ed.preview_diff(body)
        self.assertEqual(diff["files"], ["about.html", "index.html", styles.FILE])
        self.assertFalse((self.site / styles.FILE).exists())  # preview writes nothing
        self.ed.save_all(body)
        index = (self.site / "index.html").read_text(encoding="utf-8")
        self.assertIn("New title", index)
        self.assertIn(styles.LINK, index)
        self.assertIn(styles.LINK, (self.site / "about.html").read_text(encoding="utf-8"))
        self.assertEqual(self.ed.read_styles()["rules"], Styles.RULES)
        self.assertEqual(len(self.ed.list_history()), 2)  # both existing pages snapshotted before writing

    def test_pages_in_subfolders_link_the_stylesheet_at_the_top(self):
        (self.site / "about").mkdir()
        (self.site / "about" / "index.html").write_text(PAGE, encoding="utf-8")
        self.ed.save_all({"rules": Styles.RULES})
        self.assertIn('href="../site-editor.css"', (self.site / "about" / "index.html").read_text(encoding="utf-8"))
        self.assertIn('href="site-editor.css"', (self.site / "index.html").read_text(encoding="utf-8"))

    def test_saving_keeps_windows_line_endings(self):
        crlf = PAGE.replace("\n", "\r\n").encode("utf-8")
        (self.site / "index.html").write_bytes(crlf)
        h1 = next(n for n in htmlmap.parse(PAGE) if n.tag == "h1")
        self.ed.save_all({"page": "index.html", "html_edits": [{"op": "inner", "id": h1.id, "html": "Line one<br>\nline two"}]})
        saved = (self.site / "index.html").read_bytes()
        self.assertEqual(saved, crlf.replace(b"Hello <em>world</em>", b"Line one<br>\r\nline two"))  # nothing else moved
        self.ed.write_file("index.html", PAGE.replace("Hello", "Hi"))  # the code box sends LF
        self.assertNotIn(b"\n", (self.site / "index.html").read_bytes().replace(b"\r\n", b""))

    def test_unchanged_content_file_keeps_its_comments(self):
        hand = "// my notes\nwindow.SITE = { title: 'Hi', /* keep me */ items: [1, 2] };\n"
        (self.site / "content.js").write_text(hand, encoding="utf-8")
        data = self.ed.read_content()["data"]
        res = self.ed.save_all({"data": data, "rules": Styles.RULES})  # a design change; the content is as it was
        self.assertNotIn("content.js", res["saved"])
        self.assertEqual((self.site / "content.js").read_text(encoding="utf-8"), hand)
        data["title"] = "Hello"
        self.assertIn("content.js", self.ed.save_all({"data": data})["saved"])

    def test_removing_all_rules_keeps_an_empty_file(self):
        self.ed.save_all({"rules": Styles.RULES})
        self.ed.save_all({"rules": []})
        self.assertEqual(self.ed.read_styles()["rules"], [])

    def test_non_git_site_works_without_discard(self):
        self.assertFalse(self.ed.is_git)
        with self.assertRaises(PermissionError):
            self.ed.discard("index.html")


@unittest.skipUnless(launcher._app_browser(), "needs Edge or Chrome")
class BridgeInBrowser(unittest.TestCase):
    """static/bridge.js inside the real editor page, driven through a headless browser."""

    @classmethod
    def setUpClass(cls):
        import cdp
        shutil.rmtree(credstore.HOME, ignore_errors=True)
        projects.save_settings({"storage": tempfile.mkdtemp(prefix="bridge-store-")})
        site = Path(tempfile.mkdtemp(prefix="bridge-site-")) / "site"
        site.mkdir()
        (site / "index.html").write_text(PAGE, encoding="utf-8")
        cls.pid = projects.add_folder(site)["id"]
        cls.srv = editor.serve(0, "tok")
        port = cls.srv.server_address[1]
        cls.srv.RequestHandlerClass = editor.make_handler(editor.App("tok", port))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{port}"
        cls.browser = cdp.Browser()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.srv.shutdown()
        cls.srv.server_close()

    def run_in_editor(self, script: str) -> dict:
        """Open the project in the editor, wait for the page's bridge, run `script` (an async
        function body that sees the preview window as `w`), return what it returns."""
        b = self.browser
        tid = b.call("Target.createTarget", {"url": "about:blank"})["targetId"]
        sid = b.call("Target.attachToTarget", {"targetId": tid, "flatten": True})["sessionId"]
        try:
            b.call("Page.navigate", {"url": f"{self.base}/p/{self.pid}/?t=tok"}, session=sid)
            js = ("(async () => { const sleep = ms => new Promise(r => setTimeout(r, ms));"
                  " for (let i = 0; i < 200; i++) { const f = document.getElementById('preview');"
                  " if (f && f.contentWindow && f.contentWindow.SEB) break; await sleep(50); }"
                  " const w = document.getElementById('preview').contentWindow;"
                  " return JSON.stringify(await (async () => {" + script + "})()); })()")
            deadline = time.time() + 30
            while True:  # the first navigation may still be on its way through the cookie redirect
                r = b.call("Runtime.evaluate", {"expression": js, "awaitPromise": True, "returnByValue": True},
                           session=sid, timeout=40)
                if "exceptionDetails" not in r or time.time() > deadline:
                    break
                time.sleep(0.3)
            self.assertNotIn("exceptionDetails", r, r)
            return json.loads(r["result"]["value"])
        finally:
            b.call("Target.closeTarget", {"targetId": tid}, timeout=5)

    def test_ctrl_enter_finishes_text_editing_without_errors(self):
        out = self.run_in_editor("""
            const d = w.document, errors = [];
            w.addEventListener("error", e => errors.push(String(e.message)));
            const h1 = d.querySelector("h1");
            h1.dispatchEvent(new w.MouseEvent("dblclick", { bubbles: true }));
            const started = w.SEB.isEditing();
            h1.textContent = "Typed title";
            d.dispatchEvent(new w.KeyboardEvent("keydown", { key: "Enter", ctrlKey: true, bubbles: true }));
            await new Promise(r => setTimeout(r, 50));
            return { started, editing: w.SEB.isEditing(), errors, edits: S.html.map(e => e.html) };
        """)
        self.assertEqual(out, {"started": True, "editing": False, "errors": [], "edits": ["Typed title"]})


if __name__ == "__main__":
    unittest.main()
