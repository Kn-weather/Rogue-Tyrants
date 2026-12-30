"""GameForge: edit a folder of YAML game data. One file = one tab, one top-level key = one entity.

0.5: the no-code loop — edit, Build (Ctrl+B), Play. Round-trips the strict
YAML dialects (single-quoted text, indented lists, bare {dotted.refs}).
"""
import copy, hashlib, io, re, shutil, sys
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import QProcess, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QKeySequence
from PySide6.QtWidgets import *
from ruamel.yaml import YAML
from ruamel.yaml.scalarstring import SingleQuotedScalarString

yaml = YAML()
yaml.preserve_quotes = True
yaml.width = 4096
yaml.indent(sequence=4, offset=2)      # list dashes sit two under their key

HOME = Path.home() / "GameForge"
BACKUPS = Path.home() / "GameForgeBackups"
CONFIG = HOME / "config.yaml"
PROFILES = HOME / "profiles"

# ── the {dotted.ref} dialect: some games read bare refs as values ───────────
REF_RX = re.compile(r"\{([a-z0-9_]+(?:\.[a-z0-9_]+){2})\}")
MARK_RX = re.compile(r"<<REF:([a-z0-9_]+(?:\.[a-z0-9_]+){2})>>")

def mark_refs(text):
    """Bare {a.b.c} values become quoted markers so YAML sees plain strings."""
    return re.sub(r"(?m)^(\s*-?\s*[A-Za-z_]\w*:\s+)\{([a-z0-9_]+(?:\.[a-z0-9_]+){2})\}(\s*(?:#.*)?)$",
                  r"\1'<<REF:\2>>'\3", text)

def unmark_refs(text):
    # ruamel always writes the forced single quotes around the marker, and
    # only mark_refs/convert ever create markers, so this form is unambiguous
    return re.sub(r"'<<REF:([a-z0-9_]+(?:\.[a-z0-9_]+){2})>>'", r"{\1}", text)

def display(v):
    """The text the editor shows for a stored value."""
    s = str(v)
    m = MARK_RX.fullmatch(s)
    return "{" + m.group(1) + "}" if m else s

def dump(data):
    out = io.StringIO(); yaml.dump(data, out); return unmark_refs(out.getvalue())

def convert(old, text):
    """Typed text -> the value to store. Text is stored single-quoted (the
    strict dialect most games read), and {a.b.c} typing becomes a live ref."""
    t = text.strip()
    m = REF_RX.fullmatch(t)
    if m:
        return SingleQuotedScalarString("<<REF:" + m.group(1) + ">>")
    if text == "" and old is None:
        return None
    if isinstance(old, int) and not isinstance(old, bool):
        return int(text)
    if isinstance(old, float):
        return float(text)
    return SingleQuotedScalarString(text)

def blank(v):
    if isinstance(v, dict): return {k: blank(x) for k, x in v.items()}
    if isinstance(v, list): return []
    if isinstance(v, str): return SingleQuotedScalarString("")
    return None if v is None else False if isinstance(v, bool) else 0.0 if isinstance(v, float) else 0

def used(node, found):
    """Every field name in the file, with the values it has."""
    pairs = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
    for k, v in pairs:
        if isinstance(node, dict): found.setdefault(str(k), []).append(v)
        used(v, found)
    return found

def label_of(value, fields):
    """A short name for the entity list: the id's own name/title field."""
    if isinstance(value, dict):
        for f in fields:
            v = value.get(f)
            if isinstance(v, str) and v.strip() and "\n" not in v:
                return display(v)
    return None

class Combo(QComboBox):
    def wheelEvent(self, e): e.ignore()  # scrolling the page must not change values

def is_group(v):
    return isinstance(v, dict) and bool(v) and all(isinstance(x, dict) for x in v.values())

def lookup(data, path):
    for k in path: data = data[k]
    return data

class Doc:
    def __init__(self, path):
        self.path, self.error, self.data, self.undo = path, "", {}, []
        try:
            self.disk = path.read_bytes()
            data = yaml.load(mark_refs(self.disk.decode("utf-8-sig")))
            if data is not None and not isinstance(data, dict):
                raise ValueError("The top level must be named entries (key: value).")
            self.data = data if data is not None else {}
        except Exception as e:
            self.error = str(e)
        self.clean = "" if self.error else dump(self.data)
        self.original = copy.deepcopy(self.data)
    def dirty(self): return not self.error and dump(self.data) != self.clean
    def remember(self): self.undo.append(copy.deepcopy(self.data))

class Profile:
    """Per-folder settings, stored OUTSIDE the game folder (a stray file there
    can break a game's repo hygiene). Auto-detects the common layout:
    a settings folder whose parent holds build.py + index.html."""
    def __init__(self, folder):
        self.folder = folder
        self.tag = hashlib.sha1(str(folder.resolve()).encode()).hexdigest()[:6]
        self.path = PROFILES / f"{folder.name}-{self.tag}.yaml"
        self.game, self.build_cmd, self.build_dir, self.play, self.enums, self.labels = "", "", "", "", {}, {}
        self.detect()
        self.load()
    def detect(self):
        parent = self.folder.parent
        if (parent / "build.py").is_file():
            self.game = parent.name
            self.build_dir = str(parent)
            self.build_cmd = "python build.py"
            if (parent / "index.html").is_file(): self.play = str(parent / "index.html")
    def load(self):
        if not self.path.is_file(): return
        try:
            d = yaml.load(self.path.read_text(encoding="utf-8")) or {}
            for k in ("game", "build_cmd", "build_dir", "play"):
                if d.get(k): setattr(self, k, str(d[k]))
            if isinstance(d.get("enums"), dict): self.enums = d["enums"]
            if isinstance(d.get("labels"), dict): self.labels = d["labels"]
        except Exception:
            pass
    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        out = io.StringIO(); yaml.dump({"game": self.game, "build_cmd": self.build_cmd,
            "build_dir": self.build_dir, "play": self.play,
            "enums": self.enums or {}, "labels": self.labels or {}}, out)
        self.path.write_text(out.getvalue(), encoding="utf-8")
    def label_fields(self, doc):
        return [str(x) for x in self.labels.get(doc.path.stem, [])] or ["name", "title"]

class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.folder, self.docs, self.goto, self.proc = None, [], None, None
        self.resize(1100, 700)
        bar = self.addToolBar("Main"); bar.setMovable(False)
        for label, fn, key in [("Open folder", self.open, "Ctrl+O"), ("Save all", self.save, "Ctrl+S"),
                ("Undo", self.undo, "Ctrl+Z"), ("Add entity", self.add, "Ctrl+N"), ("Duplicate", self.duplicate, "Ctrl+D"),
                ("Delete entity", self.delete, ""),
                ("Add field", self.add_field, "Ctrl+Shift+N"), ("Delete field", self.delete_field, "")]:
            a = bar.addAction(label, fn); a.setShortcut(QKeySequence(key))
        bar.addSeparator()
        for label, fn, key in [("Project", self.project, ""), ("Build", self.build, "Ctrl+B"), ("Play", self.play, "Ctrl+P")]:
            a = bar.addAction(label, fn); a.setShortcut(QKeySequence(key))
        bar.addSeparator()
        for label, fn, key in [("Restore backup", self.restore, ""), ("Reload", self.reload, "F5")]:
            a = bar.addAction(label, fn); a.setShortcut(QKeySequence(key))
        self.search = QLineEdit(placeholderText="Search this tab"); self.search.textChanged.connect(self.fill_list)
        self.tabs = QTabBar(); self.tabs.currentChanged.connect(self.fill_list)
        self.names = QTreeWidget(); self.names.setHeaderHidden(True); self.names.currentItemChanged.connect(self.show_entity)
        self.fields = QTreeWidget(); self.fields.setHeaderLabels(["Field", "Value"]); self.fields.setColumnWidth(0, 240)
        split = QSplitter(); split.addWidget(self.names); split.addWidget(self.fields); split.setSizes([320, 720])
        box = QWidget(); layout = QVBoxLayout(box)
        for w in (self.tabs, self.search, split): layout.addWidget(w)
        self.setCentralWidget(box)
        self.out = QPlainTextEdit(readOnly=True)
        self.outd = QDockWidget("Build output", self); self.outd.setWidget(self.out)
        self.outd.setFeatures(QDockWidget.DockWidgetClosable); self.addDockWidget(Qt.BottomDockWidgetArea, self.outd)
        self.outd.hide()
        self.setCentralWidget(box); self.title()

    def title(self):
        game = f" - {self.profile.game}" if getattr(self, "profile", None) and self.profile.game else ""
        star = " *" if any(d.dirty() for d in self.docs) else ""
        self.setWindowTitle(f"GameForge{game} - {self.folder or 'no folder open'}{star}")
        if self.tabs.count() == len(self.docs):
            for i, d in enumerate(self.docs):
                self.tabs.setTabText(i, d.path.stem.replace("_", " ").title() + (" (error)" if d.error else "") + (" *" if d.dirty() else ""))
    def doc(self):
        i = self.tabs.currentIndex()
        return self.docs[i] if 0 <= i < len(self.docs) else None
    def key(self):
        item = self.names.currentItem()
        return tuple(item.data(0, Qt.UserRole)) if item else None

    def discard_ok(self):
        if not any(d.dirty() for d in self.docs): return True
        return QMessageBox.question(self, "Unsaved changes", "Discard unsaved changes?") == QMessageBox.Yes
    def closeEvent(self, e): e.accept() if self.discard_ok() else e.ignore()
    def open(self):
        if not self.discard_ok(): return
        path = QFileDialog.getExistingDirectory(self, "Choose your YAML folder")
        if path: self.load(Path(path))
    def reload(self):
        if self.folder and self.discard_ok(): self.load(self.folder)
    def files(self):
        return sorted(p for p in self.folder.iterdir() if p.suffix.lower() in (".yaml", ".yml") and p.stem.lower() != "schema")
    def load(self, folder):
        self.folder = folder; self.docs = [Doc(p) for p in self.files()]
        self.profile = Profile(folder)
        self.tabs.blockSignals(True)
        while self.tabs.count(): self.tabs.removeTab(0)
        for d in self.docs: self.tabs.addTab(d.path.stem.replace("_", " ").title() + (" (error)" if d.error else ""))
        self.tabs.blockSignals(False); self.fill_list()
        try:
            HOME.mkdir(exist_ok=True); CONFIG.write_text(str(folder), encoding="utf-8")
        except OSError:
            pass

    def fill_list(self, *_, select=None):
        select = select if select is not None else self.key()
        d = self.doc(); self.fields.clear()
        self.names.blockSignals(True); self.names.clear()
        chosen, text = None, self.search.text().lower()
        def node(parent, path, caption):
            item = QTreeWidgetItem(parent, [caption]); item.setData(0, Qt.UserRole, list(path))
            self.paint(item, d, path); return item
        if d and d.error:
            self.fields.addTopLevelItem(QTreeWidgetItem(["File not loaded (left unchanged)", d.error.replace("\n", " ")]))
        elif d:
            fields = self.profile.label_fields(d)
            for k, v in d.data.items():
                children = list(v.items()) if is_group(v) else []
                found = [(c, x) for c, x in children if text in f"{k} {c} {label_of(x, fields) if isinstance(x, dict) else x} {x}".lower()]
                if (not found) if children else (text not in f"{k} {v}".lower()): continue
                top = node(self.names.invisibleRootItem(), (k,), str(k))
                for item, path in [(top, (k,))] + [
                        (node(top, (k, c), f"{c}  \u2014  {lab}" if (lab := label_of(x, fields)) else str(c)), (k, c))
                        for c, x in found]:
                    if path == select: chosen = item
                top.setExpanded(True)
        self.names.blockSignals(False)
        if chosen: self.names.setCurrentItem(chosen); self.show_entity()
        self.title()
    def paint(self, item, d, path):
        try: old = lookup(d.original, path)
        except (KeyError, TypeError): return item.setForeground(0, QColor("#2e9e44"))
        changed = lookup(d.data, path) != old
        item.setData(0, Qt.ForegroundRole, QColor("#d97706") if changed else None)

    def show_entity(self, *_):
        self.fields.clear(); self.refs = []
        d, path = self.doc(), self.key()
        if d is None or path is None: return
        self.known = used(d.data, {})
        value = lookup(d.data, path)
        head = QTreeWidgetItem(self.fields, ["ID"])
        ident = QLineEdit(str(path[-1])); ident.setReadOnly(True)
        self.fields.setItemWidget(head, 1, ident)
        if is_group(value) and len(path) == 1:
            QTreeWidgetItem(self.fields, ["", "Group: pick an entry under it on the left."])
        elif isinstance(value, (dict, list)): self.branch(self.fields.invisibleRootItem(), value)
        else: self.field(self.fields.invisibleRootItem(), lookup(d.data, path[:-1]), path[-1])
        self.fields.expandAll()
        for i, (box, name) in enumerate(self.refs):
            if self.goto and box is self.goto[0] and name == self.goto[1]:
                for row in self.fields.findItems("*", Qt.MatchWildcard | Qt.MatchRecursive):
                    if row.data(0, Qt.UserRole) == i:
                        self.fields.setCurrentItem(row); self.fields.scrollToItem(row)
                        w = self.fields.itemWidget(row, 1)
                        if w: w.setFocus()
                self.goto = None
    def branch(self, parent, box):
        for k in (box.keys() if isinstance(box, dict) else range(len(box))):
            self.field(parent, box, k)
    def field(self, parent, box, k):
        value = box[k]; row = QTreeWidgetItem(parent, [str(k)])
        row.setData(0, Qt.UserRole, len(self.refs)); self.refs.append((box, k))
        if isinstance(value, (dict, list)): return self.branch(row, value)
        flag = type(value).__name__ == "ScalarBoolean"
        if isinstance(value, bool) or flag:
            w = QCheckBox(); w.setChecked(bool(value))
            w.toggled.connect(lambda on: self.change(box, k, on))
        elif isinstance(value, str) and "\n" in str(value):
            w = QPlainTextEdit(display(value)); w.setFixedHeight(80)
            w.textChanged.connect(lambda: self.change(box, k, SingleQuotedScalarString(w.toPlainText())))
        else:
            shown = "" if value is None else display(value)
            choices = sorted({display(x) for x in self.known.get(str(k), []) if isinstance(x, str) and str(x) and "\n" not in str(x)})
            choices += [x for x in self.profile.enums.get(str(k), []) if x not in choices]
            if isinstance(value, str) and len(choices) > 1:
                combo = Combo(); combo.setEditable(True); combo.setInsertPolicy(QComboBox.NoInsert)
                combo.addItems(choices); combo.setCurrentText(shown)
                w, holder = combo.lineEdit(), combo
                combo.textActivated.connect(lambda _: done())
            else:
                w = holder = QLineEdit(shown)
            def done(w=w):
                if w.text() == ("" if box[k] is None else display(box[k])): return
                try: self.change(box, k, convert(box[k], w.text()))
                except ValueError:
                    w.setText(display(box[k])); self.statusBar().showMessage(f"{k} needs a number", 5000)
            w.editingFinished.connect(done)
            w = holder
        self.fields.setItemWidget(row, 1, w)
    def change(self, box, k, value):
        d = self.doc()
        d.remember(); box[k] = value
        self.repaint_names(); self.title()

    def selected(self):
        row = self.fields.currentItem()
        index = row.data(0, Qt.UserRole) if row else None
        return None if index is None else self.refs[index]
    def repaint_names(self):
        item = self.names.currentItem()
        while item:
            self.paint(item, self.doc(), tuple(item.data(0, Qt.UserRole))); item = item.parent()
    def refresh(self):
        self.repaint_names()
        QTimer.singleShot(0, self.show_entity); self.title()
    def add_field(self):
        self.commit()
        if self.key() is None or (self.key() == self.group()):
            return QMessageBox.information(self, "Add field", "Pick an entry on the left first.")
        target = lookup(self.doc().data, self.key())
        if self.selected():
            box, k = self.selected()
            target = box[k] if isinstance(box[k], (dict, list)) else box
        if not isinstance(target, (dict, list)):
            return QMessageBox.information(self, "Add field", "This entry is a single value, so it can't hold fields.")
        types = {"Text": "", "Whole number": 0, "Decimal": 0.0, "True/False": False, "Group": {}, "List": []}
        name, sample = None, None
        if isinstance(target, dict):
            known = used(self.doc().data, {})
            options = sorted(n for n in known if n not in target)
            name, ok = QInputDialog.getItem(self, "Add field", "Pick a field or type a new name:", options, 0, True)
            name = name.strip()
            if not ok or not name: return
            if name in target: return QMessageBox.warning(self, "Add field", "That field already exists.")
            if name in known: sample = known[name][0]
        if sample is None:
            kind, ok = QInputDialog.getItem(self, "Add field", "Type:", list(types), 0, False)
            if not ok: return
            sample = types[kind]
        self.doc().remember()
        if name is None: target.append(blank(sample)); name = len(target) - 1
        else: target[name] = blank(sample)
        self.goto = (target, name)
        self.refresh()
    def delete_field(self):
        ref = self.selected()
        if not ref: return
        box, k = ref
        if QMessageBox.question(self, "Delete field", f"Delete {k}?") != QMessageBox.Yes: return
        self.doc().remember(); del box[k]; self.refresh()

    def commit(self):
        w = QApplication.focusWidget()
        if isinstance(w, QLineEdit): w.editingFinished.emit()
    def group(self):
        """Path of the group that new entries go into."""
        path, d = self.key(), self.doc()
        return path[:1] if path and is_group(d.data[path[0]]) else ()
    def insert(self, group, value):
        d = self.doc(); box = lookup(d.data, group)
        name, ok = QInputDialog.getText(self, "Entity ID", "New permanent ID:", text="new_id")
        name = name.strip()
        if not ok: return
        if not name or name in box: return QMessageBox.warning(self, "Not added", "The ID is empty or already used.")
        d.remember()
        if isinstance(value, dict):
            try: value.lc.line = value.lc.col = None   # a copied entry has no file position yet
            except AttributeError: pass
        box[name] = value
        self.search.clear(); self.fill_list(select=group + (name,))
    def add(self):
        self.commit(); d = self.doc()
        if not d or d.error: return
        group = self.group()
        self.insert(group, blank(next(iter(d.data[group[0]].values()))) if group else {"name": ""})
    def duplicate(self):
        self.commit()
        if self.key(): self.insert(self.key()[:-1], copy.deepcopy(lookup(self.doc().data, self.key())))
    def delete(self):
        path = self.key()
        if not path or QMessageBox.question(self, "Delete", f"Delete {path[-1]} and everything in it? Other entries that use this ID are not updated.") != QMessageBox.Yes: return
        d = self.doc(); d.remember(); del lookup(d.data, path[:-1])[path[-1]]; self.fill_list()
    def undo(self):
        d = self.doc()
        if d and d.undo: d.data = d.undo.pop(); self.fill_list()

    # ── project / build / play: the no-code loop ───────────────────────────
    def project(self):
        p = self.profile
        dlg = QDialog(self); dlg.setWindowTitle("Project")
        form = QFormLayout(dlg)
        game = QLineEdit(p.game); cmd = QLineEdit(p.build_cmd)
        wdir = QLineEdit(p.build_dir); play = QLineEdit(p.play)
        enums = QPlainTextEdit(", ".join(f"{k}: {', '.join(v)}" for k, v in p.enums.items()))
        enums.setPlaceholderText("one per line:  facing: west, east")
        rows = [("Game name", game), ("Build command", cmd), ("Build folder", wdir), ("Play file", play), ("Drop-down lists", enums)]
        for label, w in rows: form.addRow(label, w)
        hint = QLabel("Changes are stored outside the game folder, so the game's repo checks stay green.")
        hint.setWordWrap(True); form.addRow(hint)
        btns = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Close); form.addRow(btns)
        btns.accepted.connect(dlg.accept)
        if dlg.exec() != QDialog.Accepted: return
        p.game, p.build_cmd, p.build_dir, p.play = game.text().strip(), cmd.text().strip(), wdir.text().strip(), play.text().strip()
        p.enums = {}
        for line in enums.toPlainText().splitlines():
            if ":" in line:
                k, _, rest = line.partition(":")
                vals = [x.strip() for x in rest.split(",") if x.strip()]
                if k.strip() and vals: p.enums[k.strip()] = vals
        p.save(); self.title()
        self.statusBar().showMessage(f"Project saved for {p.game or self.folder.name}.", 5000)

    def build(self):
        self.commit()
        p = getattr(self, "profile", None)
        if not p or not p.build_cmd or not p.build_dir:
            return QMessageBox.information(self, "Build", "No build command is set. Use the Project button.")
        if any(d.dirty() for d in self.docs):
            if QMessageBox.question(self, "Build", "Save the changes first, then build?") != QMessageBox.Yes:
                return
            self.save()
            if any(d.dirty() for d in self.docs):
                return QMessageBox.critical(self, "Build", "The files did not save, so nothing was built.")
        if self.proc is not None:
            return QMessageBox.information(self, "Build", "A build is already running.")
        self.outd.show(); self.out.clear()
        self.out.appendPlainText(f"$ {p.build_cmd}   (in {p.build_dir})\n")
        args = QProcess.splitCommand(p.build_cmd)
        self.proc = QProcess(self)
        self.proc.setWorkingDirectory(p.build_dir)
        self.proc.readyReadStandardOutput.connect(lambda: self.out.appendPlainText(
            bytes(self.proc.readAllStandardOutput()).decode("utf-8", "replace").rstrip("\n")))
        self.proc.readyReadStandardError.connect(lambda: self.out.appendPlainText(
            bytes(self.proc.readAllStandardError()).decode("utf-8", "replace").rstrip("\n")))
        self.proc.finished.connect(self.built)
        self.proc.start(args[0], args[1:])
        self.statusBar().showMessage("Building…")
    def built(self, code, _status):
        self.proc.deleteLater(); self.proc = None
        out = self.out.toPlainText()
        if code == 0:
            self.statusBar().showMessage("Build OK — the game is updated. Press Play.", 8000)
        else:
            self.statusBar().showMessage("Build failed — see the output panel.", 8000)
            m = re.search(r"([A-Za-z0-9_ .\-\/]+\.ya?ml)[^\n]*?line (\d+)", out)
            if not m:
                m = re.search(r"([A-Za-z0-9_ .\-\/]+\.ya?ml)", out)
            if m:
                self.jump(m.group(1).strip(), int(m.group(2)) if m.lastindex == 2 else None)
    def jump(self, filename, line):
        """Switch to the erroring file's tab and, when the build names a line,
        select the entity that line belongs to (entries keep their own start
        lines from the parser)."""
        name = Path(filename).name
        for i, d in enumerate(self.docs):
            if d.path.name == name:
                self.tabs.setCurrentIndex(i)
                if line:
                    starts = []
                    def collect(node, path):
                        for k, v in (node.items() if isinstance(node, dict) else []):
                            start = getattr(getattr(v, "lc", None), "line", None)
                            if start is not None and start < line:
                                starts.append((start, path + (k,)))
                            if isinstance(v, dict) and len(path) < 2:
                                collect(v, path + (k,))
                    collect(d.data, ())
                    if starts:
                        starts.sort()
                        self.fill_list(select=starts[-1][1])
                self.statusBar().showMessage(f"Jumped to {name}" + (f" line {line}" if line else "") + " — see the output panel.", 8000)
                return
    def play(self):
        p = getattr(self, "profile", None)
        if not p or not p.play:
            return QMessageBox.information(self, "Play", "No game file is set. Use the Project button.")
        target = Path(p.play)
        if not target.is_absolute() and self.folder:
            target = (self.folder / target).resolve()
        if not target.is_file():
            return QMessageBox.warning(self, "Play", f"Can't find {target}.\nBuild the game first?")
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))

    def backup(self):
        tag = hashlib.sha1(str(self.folder.resolve()).encode()).hexdigest()[:6]
        dest = BACKUPS / f"{self.folder.name}-{tag}" / datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        dest.mkdir(parents=True)
        for p in self.files(): shutil.copy2(p, dest / p.name)
        return dest
    def save(self):
        self.commit()
        dirty = [d for d in self.docs if d.dirty()]
        if not dirty: return
        try:
            for d in dirty:
                if d.path.read_bytes() != d.disk:
                    raise OSError(f"{d.path.name} changed outside GameForge. Nothing was saved; reload first.")
            self.backup()
            for d in dirty:
                text = dump(d.data); temp = d.path.with_suffix(".tmp")
                temp.write_text(text, encoding="utf-8", newline="\n"); temp.replace(d.path)
                d.clean, d.disk = text, d.path.read_bytes()
            self.statusBar().showMessage(f"Saved {len(dirty)} file(s). Backup made first.", 5000)
        except OSError as e:
            QMessageBox.critical(self, "Save failed", str(e))
        self.title()
    def restore(self):
        if not self.folder or not self.discard_ok(): return
        src = QFileDialog.getExistingDirectory(self, "Choose a backup to restore", str(BACKUPS))
        if not src: return
        found = [p for p in Path(src).iterdir() if p.suffix.lower() in (".yaml", ".yml")]
        if not found: return QMessageBox.warning(self, "Restore", "No YAML files in that folder.")
        if QMessageBox.question(self, "Restore", f"Overwrite {len(found)} file(s) in {self.folder}?") != QMessageBox.Yes: return
        self.backup()
        for p in found: shutil.copy2(p, self.folder / p.name)
        self.load(self.folder)

if __name__ == "__main__":
    app = QApplication(sys.argv); win = Main(); win.show()
    start = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if start is None and CONFIG.is_file():
        try:
            last = Path(CONFIG.read_text(encoding="utf-8").strip())
            if last.is_dir(): start = last
        except OSError:
            pass
    if start: win.load(start)
    sys.exit(app.exec())
