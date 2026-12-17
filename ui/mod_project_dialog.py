"""Qt interface for the Mod Project Builder."""
from pathlib import Path
from PySide6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QTextEdit,QPushButton,QFileDialog,QMessageBox,QFormLayout,QComboBox
from modules.mod_project_builder import create_project,validate_project,export_project
class ModProjectDialog(QDialog):
    def __init__(self,parent=None,suggested_parent=None):
        super().__init__(parent); self.setWindowTitle("Mod Project Builder"); self.resize(720,620); self.project_path=None
        root=QVBoxLayout(self); heading=QLabel("CREATE A COMMUNITY MOD PROJECT"); heading.setObjectName("SectionTitle"); root.addWidget(heading)
        intro=QLabel("Create a structured workspace for your own mod assets, documentation and research."); intro.setWordWrap(True); root.addWidget(intro)
        form=QFormLayout(); self.name=QLineEdit(); self.name.setPlaceholderText("e.g. Desert Operations")
        self.author=QLineEdit(); self.description=QTextEdit(); self.description.setMaximumHeight(85)
        self.target=QComboBox(); self.target.setEditable(True); self.target.addItems(["Project IGI 2","Project IGI","Community / experimental"])
        self.tags=QLineEdit(); self.tags.setPlaceholderText("missions, textures, campaign")
        self.parent_path=QLineEdit(str(suggested_parent or Path.home()/"IGI-Mod-Projects"))
        browse=QPushButton("Browse…"); browse.clicked.connect(self._browse)
        row=QHBoxLayout(); row.addWidget(self.parent_path,1); row.addWidget(browse); holder=QLabel(); holder.setLayout(row)
        form.addRow("Project name",self.name); form.addRow("Author",self.author); form.addRow("Description",self.description)
        form.addRow("Target game",self.target); form.addRow("Tags",self.tags); form.addRow("Create inside",holder); root.addLayout(form)
        actions=QHBoxLayout(); create=QPushButton("Create Project"); create.setObjectName("PrimaryButton"); create.clicked.connect(self._create); actions.addWidget(create)
        validate=QPushButton("Validate Project…"); validate.clicked.connect(self._validate); actions.addWidget(validate)
        package=QPushButton("Export ZIP…"); package.clicked.connect(self._package); actions.addWidget(package); root.addLayout(actions)
        self.status=QLabel("No project created yet."); self.status.setWordWrap(True); root.addWidget(self.status); root.addStretch(1)
        note=QLabel("Original game files are never copied or modified. ZIP export includes only files inside the selected project folder."); note.setWordWrap(True); note.setObjectName("MetricNote"); root.addWidget(note)
    def _browse(self):
        folder=QFileDialog.getExistingDirectory(self,"Choose parent folder",self.parent_path.text())
        if folder: self.parent_path.setText(folder)
    def _create(self):
        try:
            result=create_project(self.parent_path.text(),self.name.text(),self.author.text(),self.description.toPlainText(),self.target.currentText(),self.tags.text())
            self.project_path=Path(result["path"]); self.status.setText("Created: "+str(self.project_path))
            QMessageBox.information(self,"Project created","Workspace created successfully. Add only assets you created or may use.\n\n"+str(self.project_path))
        except (OSError,ValueError) as exc: QMessageBox.critical(self,"Creation failed",str(exc))
    def _choose(self):
        return QFileDialog.getExistingDirectory(self,"Choose project folder",str(self.project_path or Path(self.parent_path.text()).expanduser()))
    def _validate(self):
        folder=str(self.project_path) if self.project_path else self._choose()
        if not folder: return
        try:
            r=validate_project(folder); message=("VALID PROJECT" if r["valid"] else "ISSUES FOUND")+f"\nName: {r['name']}\nFolders: {r['folders_ok']}/{r['folder_total']}"
            if r["issues"]: message+="\n"+"\n".join("• "+x for x in r["issues"])
            self.status.setText(message); QMessageBox.information(self,"Validation",message)
        except OSError as exc: QMessageBox.critical(self,"Validation failed",str(exc))
    def _package(self):
        folder=str(self.project_path) if self.project_path else self._choose()
        if not folder: return
        out,_=QFileDialog.getSaveFileName(self,"Export project ZIP",Path(folder).name+".zip","ZIP archive (*.zip)")
        if not out: return
        if not out.lower().endswith(".zip"): out+=".zip"
        try:
            r=export_project(folder,out); message=f"Package created: {r['path']}\nFiles: {r['files']}\nSize: {r['size']:,} bytes"
            self.status.setText(message); QMessageBox.information(self,"Export complete",message)
        except (OSError,ValueError) as exc: QMessageBox.critical(self,"Export failed",str(exc))
