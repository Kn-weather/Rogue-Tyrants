"""GameForge: edit a folder of YAML game data. One file = one tab, one top-level key = one entity."""
import copy, hashlib, io, shutil, sys
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QKeySequence
from PySide6.QtWidgets import *
from ruamel.yaml import YAML

yaml = YAML()
yaml.preserve_quotes = True
yaml.width = 4096
BACKUPS = Path.home() / "GameForgeBackups"

def dump(data):
    out = io.StringIO(); yaml.dump(data, out); return out.getvalue()

def convert(old, text):
    if isinstance(old, int): return int(text)
    if isinstance(old, float): return float(text)
    if isinstance(old, str): return type(old)(text)
    return text if text else None

def blank(v):
    if isinstance(v, dict): return {k: blank(x) for k, x in v.items()}
    if isinstance(v, list): return []
    if isinstance(v, str): return type(v)("")
    return None if v is None else False if isinstance(v, bool) else 0.0 if isinstance(v, float) else 0

def used(node, found):
    """Every field name in the file, with the values it has."""
    pairs = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
    for k, v in pairs:
        if isinstance(node, dict): found.setdefault(str(k), []).append(v)
        used(v, found)
    return found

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
            data = yaml.load(self.disk.decode("utf-8-sig"))
            if data is not None and not isinstance(data, dict):
                raise ValueError("The top level must be named entries (key: value).")
            self.data = data if data is not None else {}
        except Exception as e:
            self.error = str(e)
        self.clean = "" if self.error else dump(self.data)
        self.original = copy.deepcopy(self.data)
    def dirty(self): return not self.error and dump(self.data) != self.clean
    def remember(self): self.undo.append(copy.deepcopy(self.data))

class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.folder, self.docs, self.goto = None, [], None
        self.resize(1000, 650)
        bar = self.addToolBar("Main"); bar.setMovable(False)
        for label, fn, key in [("Open folder", self.open, "Ctrl+O"), ("Save all", self.save, "Ctrl+S"),
                ("Undo", self.undo, "Ctrl+Z"), ("Add entity", self.add, "Ctrl+N"), ("Duplicate", self.duplicate, "Ctrl+D"),
                ("Delete entity", self.delete, ""),
                ("Add field", self.add_field, "Ctrl+Shift+N"), ("Delete field", self.delete_field, ""), ("Restore backup", self.restore, ""), ("Reload", self.reload, "F5")]:
            a = bar.addAction(label, fn); a.setShortcut(QKeySequence(key))
        self.search = QLineEdit(placeholderText="Search this tab"); self.search.textChanged.connect(self.fill_list)
        self.tabs = QTabBar(); self.tabs.currentChanged.connect(self.fill_list)
        self.names = QTreeWidget(); self.names.setHeaderHidden(True); self.names.currentItemChanged.connect(self.show_entity)
        self.fields = QTreeWidget(); self.fields.setHeaderLabels(["Field", "Value"]); self.fields.setColumnWidth(0, 240)
        split = QSplitter(); split.addWidget(self.names); split.addWidget(self.fields); split.setSizes([280, 720])
        box = QWidget(); layout = QVBoxLayout(box)
        for w in (self.tabs, self.search, split): layout.addWidget(w)
        self.setCentralWidget(box); self.title()

    def title(self):
        star = " *" if any(d.dirty() for d in self.docs) else ""
        self.setWindowTitle(f"GameForge - {self.folder or 'no folder open'}{star}")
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
        self.tabs.blockSignals(True)
        while self.tabs.count(): self.tabs.removeTab(0)
        for d in self.docs: self.tabs.addTab(d.path.stem.replace("_", " ").title() + (" (error)" if d.error else ""))
        self.tabs.blockSignals(False); self.fill_list()

    def fill_list(self, *_, select=None):
        select = select if select is not None else self.key()
        d = self.doc(); self.fields.clear()
        self.names.blockSignals(True); self.names.clear()
        chosen, text = None, self.search.text().lower()
        def node(parent, path, value):
            item = QTreeWidgetItem(parent, [str(path[-1])]); item.setData(0, Qt.UserRole, list(path))
            self.paint(item, d, path); return item
        if d and d.error:
            self.fields.addTopLevelItem(QTreeWidgetItem(["File not loaded (left unchanged)", d.error.replace("\n", " ")]))
        elif d:
            for k, v in d.data.items():
                children = list(v.items()) if is_group(v) else []
                found = [(c, x) for c, x in children if text in f"{k} {c} {x}".lower()]
                if (not found) if children else (text not in f"{k} {v}".lower()): continue
                top = node(self.names.invisibleRootItem(), (k,), v)
                for item, path in [(top, (k,))] + [(node(top, (k, c), x), (k, c)) for c, x in found]:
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
        elif isinstance(value, str) and "\n" in value:
            w = QPlainTextEdit(str(value)); w.setFixedHeight(80)
            w.textChanged.connect(lambda: self.change(box, k, type(value)(w.toPlainText())))
        else:
            shown = "" if value is None else str(value)
            choices = sorted({str(x) for x in self.known.get(str(k), []) if isinstance(x, str) and x and "\n" not in x})
            if isinstance(value, str) and len(choices) > 1:
                combo = Combo(); combo.setEditable(True); combo.setInsertPolicy(QComboBox.NoInsert)
                combo.addItems(choices); combo.setCurrentText(shown)
                w, holder = combo.lineEdit(), combo
                combo.textActivated.connect(lambda _: done())
            else:
                w = holder = QLineEdit(shown)
            def done(w=w):
                if w.text() == ("" if box[k] is None else str(box[k])): return
                try: self.change(box, k, convert(box[k], w.text()))
                except ValueError:
                    w.setText(str(box[k])); self.statusBar().showMessage(f"{k} needs a number", 5000)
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
        d.remember(); box[name] = value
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
                temp.write_text(text, encoding="utf-8"); temp.replace(d.path)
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
    if len(sys.argv) > 1: win.load(Path(sys.argv[1]))
    sys.exit(app.exec())
