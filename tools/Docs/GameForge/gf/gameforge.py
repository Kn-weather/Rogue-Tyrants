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
        self.folder, self.docs = None, []
        self.resize(1000, 650)
        bar = self.addToolBar("Main"); bar.setMovable(False)
        for label, fn, key in [("Open folder", self.open, "Ctrl+O"), ("Save all", self.save, "Ctrl+S"),
                ("Undo", self.undo, "Ctrl+Z"), ("Add", self.add, "Ctrl+N"), ("Duplicate", self.duplicate, "Ctrl+D"),
                ("Delete", self.delete, ""), ("Restore backup", self.restore, ""), ("Reload", self.reload, "F5")]:
            a = bar.addAction(label, fn); a.setShortcut(QKeySequence(key))
        self.search = QLineEdit(placeholderText="Search this tab"); self.search.textChanged.connect(self.fill_list)
        self.tabs = QTabBar(); self.tabs.currentChanged.connect(self.fill_list)
        self.names = QListWidget(); self.names.currentItemChanged.connect(self.show_entity)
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
        return item.data(Qt.UserRole) if item else None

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
        d = self.doc(); self.names.clear(); self.fields.clear()
        if d and d.error:
            self.fields.addTopLevelItem(QTreeWidgetItem(["File not loaded (left unchanged)", d.error.replace("\n", " ")]))
        elif d:
            for k, v in d.data.items():
                if self.search.text().lower() not in f"{k} {v}".lower(): continue
                item = QListWidgetItem(str(k)); item.setData(Qt.UserRole, k); self.paint(item, d, k)
                self.names.addItem(item)
                if k == select: self.names.setCurrentItem(item)
        self.title()
    def paint(self, item, d, k):
        if k not in d.original: item.setForeground(QColor("#2e9e44"))
        elif d.data[k] != d.original[k]: item.setForeground(QColor("#d97706"))

    def show_entity(self, *_):
        self.fields.clear()
        d, k = self.doc(), self.key()
        if d is None or k is None: return
        if isinstance(d.data[k], (dict, list)): self.branch(self.fields.invisibleRootItem(), d.data[k])
        else: self.field(self.fields.invisibleRootItem(), d.data, k)
        self.fields.expandAll()
    def branch(self, parent, box):
        for k in (box.keys() if isinstance(box, dict) else range(len(box))):
            self.field(parent, box, k)
    def field(self, parent, box, k):
        value = box[k]; row = QTreeWidgetItem(parent, [str(k)])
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
            w = QLineEdit(shown)
            def done():
                if w.text() == ("" if box[k] is None else str(box[k])): return
                try: self.change(box, k, convert(box[k], w.text()))
                except ValueError:
                    w.setText(str(box[k])); self.statusBar().showMessage(f"{k} needs a number", 5000)
            w.editingFinished.connect(done)
        self.fields.setItemWidget(row, 1, w)
    def change(self, box, k, value):
        d = self.doc()
        d.remember(); box[k] = value
        item = self.names.currentItem(); self.paint(item, d, self.key()); self.title()

    def commit(self):
        w = QApplication.focusWidget()
        if isinstance(w, QLineEdit): w.editingFinished.emit()
    def ask_name(self, suggestion):
        d = self.doc()
        name, ok = QInputDialog.getText(self, "Entity ID", "New permanent ID:", text=suggestion)
        name = name.strip()
        if ok and name and name not in d.data: return name
        if ok: QMessageBox.warning(self, "Not added", "The ID is empty or already used.")
    def insert(self, value):
        d = self.doc(); name = self.ask_name("new_id")
        if not name: return
        d.remember(); d.data[name] = value if value is not None else {"name": name}
        self.search.clear(); self.fill_list(select=name)
    def add(self):
        self.commit()
        if self.doc() and not self.doc().error: self.insert(None)
    def duplicate(self):
        self.commit()
        if self.key() is not None: self.insert(copy.deepcopy(self.doc().data[self.key()]))
    def delete(self):
        k = self.key()
        if k is None or QMessageBox.question(self, "Delete", f"Delete {k}? Other entries that use this ID are not updated.") != QMessageBox.Yes: return
        self.doc().remember(); del self.doc().data[k]; self.fill_list()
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
