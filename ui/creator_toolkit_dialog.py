"""Creator toolkit UI: ten practical local project utilities."""
from pathlib import Path
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QFormLayout,QLabel,QPushButton,
 QLineEdit,QTextEdit,QFileDialog,QMessageBox,QTableWidget,QTableWidgetItem,QHeaderView,
 QCheckBox,QComboBox,QWidget)
from modules import creator_toolkit as tools

class CreatorToolkitDialog(QDialog):
 def __init__(self,workspace=None,parent=None):
  super().__init__(parent); self.workspace=Path(workspace).resolve() if workspace else None
  self.rename_plan=[]; self.last_dependencies=None
  self.setWindowTitle("Creator & Modding Toolkit"); self.resize(1120,760)
  root=QVBoxLayout(self); heading=QLabel("CREATOR TOOLKIT  •  10 WORKSPACE & RELEASE TOOLS")
  heading.setObjectName("SectionTitle"); root.addWidget(heading)
  row=QHBoxLayout(); self.root_edit=QLineEdit(str(self.workspace or "")); self.root_edit.setPlaceholderText("Choose project workspace…")
  browse=QPushButton("Browse…"); browse.clicked.connect(self._browse); row.addWidget(self.root_edit,1); row.addWidget(browse); root.addLayout(row)
  self.tabs=QComboBox(); self.tabs.addItems(["Workspace Reports","Batch Rename","Backup & Restore","Asset Dependencies","Release & Journal"])
  self.tabs.currentIndexChanged.connect(self._panel); root.addWidget(self.tabs)
  self.panel=QWidget(); root.addWidget(self.panel,1); self.status=QLabel("Local-only tools. Original files are unchanged unless you explicitly apply a rename.")
  self.status.setWordWrap(True); self.status.setObjectName("MetricNote"); root.addWidget(self.status); self._panel(0)
 def _root(self):
  p=Path(self.root_edit.text().strip()).expanduser().resolve()
  if not p.is_dir(): raise ValueError("Choose an existing workspace folder.")
  return p
 def _browse(self):
  p=QFileDialog.getExistingDirectory(self,"Choose workspace",self.root_edit.text() or str(Path.home()))
  if p: self.root_edit.setText(p)
 def _panel(self,index):
  old=self.panel.layout()
  if old:
   while old.count():
    item=old.takeAt(0)
    if item.widget(): item.widget().deleteLater()
   QWidget._clear= None
   import shiboken6; shiboken6.delete(old)
  layout=QVBoxLayout(self.panel)
  if index==0:
   self._button(layout,"1. Scan Workspace & Build Portfolio",self._scan)
   self._button(layout,"2. Compare Two Assets…",self._compare)
   self._button(layout,"3. Export Portfolio Report…",self._portfolio)
   self._button(layout,"4. Build Release Checklist",self._checklist)
   self.table=self._table(["Path","Extension","Bytes","SHA-256"]); layout.addWidget(self.table,1)
  elif index==1:
   form=QFormLayout(); self.find=QLineEdit(); self.replace=QLineEdit(); self.recursive=QCheckBox("Include subfolders"); self.recursive.setChecked(True)
   form.addRow("Find in filename",self.find); form.addRow("Replace with",self.replace); form.addRow("",self.recursive); layout.addLayout(form)
   self._button(layout,"5. Preview Batch Rename",self._rename_preview); self._button(layout,"Apply Rename Plan",self._rename_apply)
   self.table=self._table(["Current filename","Proposed filename","Status"]); layout.addWidget(self.table,1)
  elif index==2:
   self._button(layout,"6. Create Workspace Snapshot…",self._backup)
   self._button(layout,"7. Verify Snapshot Integrity…",self._verify_backup)
   self._button(layout,"Restore Snapshot to Empty Folder…",self._restore_backup)
   layout.addWidget(QLabel("Restore only targets a new or empty folder; it never overwrites existing files."))
  elif index==3:
   self._button(layout,"8. Analyze Mission Asset Dependencies…",self._dependencies)
   self.table=self._table(["Mission","Asset","Category","Exists","Bytes"]); layout.addWidget(self.table,1)
   self._button(layout,"Export Dependency CSV…",self._dependency_export)
  else:
   form=QFormLayout(); self.category=QComboBox(); self.category.addItems(["Note","Decision","TODO","Test","Release"])
   self.entry=QTextEdit(); self.entry.setPlaceholderText("Record a project decision, TODO, test result or release note…")
   form.addRow("Entry type",self.category); form.addRow("Journal entry",self.entry); layout.addLayout(form)
   self._button(layout,"9. Append to Project Journal",self._journal)
   self._button(layout,"10. Export Release Checklist…",self._checklist_export)
  layout.addStretch(1)
 def _button(self,layout,label,callback):
  b=QPushButton(label); b.clicked.connect(callback); layout.addWidget(b)
 def _table(self,headers):
  t=QTableWidget(0,len(headers)); t.setHorizontalHeaderLabels(headers)
  t.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch)
  t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers); return t
 def _fill(self,rows,keys):
  self.table.setRowCount(len(rows))
  for i,row in enumerate(rows):
   for j,key in enumerate(keys): self.table.setItem(i,j,QTableWidgetItem(str(row.get(key,""))))
 def _error(self,title,exc): QMessageBox.warning(self,title,str(exc))
 def _scan(self):
  try:
   r=tools.scan_workspace(self._root()); self._fill(r["files"],["path","extension","size","sha256"])
   self.status.setText(f"{r['count']} files • {r['total_bytes']:,} bytes • {r['skipped']} skipped.")
  except Exception as e: self._error("Scan failed",e)
 def _compare(self):
  try:
   a,_=QFileDialog.getOpenFileName(self,"Choose first asset",str(self._root()))
   if not a:return
   b,_=QFileDialog.getOpenFileName(self,"Choose second asset",str(self._root()))
   if not b:return
   r=tools.compare_assets(a,b)
   QMessageBox.information(self,"Asset comparison",f"Same size: {r['same_size']}\nSame SHA-256: {r['same_hash']}\nA: {r['first_size']} bytes • {r['first_extension']}\nB: {r['second_size']} bytes • {r['second_extension']}\n\nSHA-256 A: {r['first_hash']}\nSHA-256 B: {r['second_hash']}")
  except Exception as e:self._error("Compare failed",e)
 def _portfolio(self):
  try:
   p,_=QFileDialog.getSaveFileName(self,"Export portfolio","workspace_portfolio.md","Markdown (*.md)")
   if p:
    r=tools.export_workspace_portfolio(self._root(),p); QMessageBox.information(self,"Exported",f"{r['report']['count']} files indexed.\n{p}")
  except Exception as e:self._error("Portfolio failed",e)
 def _checklist(self):
  try:
   r=tools.build_release_checklist(self._root()); lines=[("PASS" if x["passed"] else "TODO")+"  "+x["label"] for x in r["checks"]]
   QMessageBox.information(self,"Release checklist",f"{r['passed']}/{r['total']} checks complete\n\n"+"\n".join(lines))
  except Exception as e:self._error("Checklist failed",e)
 def _rename_preview(self):
  try:
   self.rename_plan=tools.plan_batch_rename(self._root(),self.find.text(),self.replace.text(),self.recursive.isChecked())
   rows=[{"source":Path(x["source"]).name,"destination":Path(x["destination"]).name,"status":"Ready" if x["changed"] else "Unchanged"} for x in self.rename_plan]
   self._fill(rows,["source","destination","status"]); self.status.setText(f"{len(rows)} files in preview. Nothing renamed yet.")
  except Exception as e:self._error("Rename preview failed",e)
 def _rename_apply(self):
  if not self.rename_plan: QMessageBox.information(self,"No plan","Preview a rename plan first."); return
  if QMessageBox.question(self,"Apply rename",f"Rename {sum(x['changed'] for x in self.rename_plan)} files?",QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:return
  try:
   n=tools.apply_batch_rename(self.rename_plan); self.rename_plan=[]; self.status.setText(f"{n} filenames updated.")
  except Exception as e:self._error("Rename failed",e)
 def _backup(self):
  try:
   p,_=QFileDialog.getSaveFileName(self,"Create snapshot",self._root().name+"_snapshot.zip","ZIP (*.zip)")
   if p:
    r=tools.create_workspace_snapshot(self._root(),p); QMessageBox.information(self,"Snapshot created",f"{r['files']} files • {r['size']:,} bytes\n{p}")
  except Exception as e:self._error("Backup failed",e)
 def _verify_backup(self):
  p,_=QFileDialog.getOpenFileName(self,"Verify snapshot","","ZIP (*.zip)")
  if not p:return
  try:
   r=tools.inspect_workspace_snapshot(p); QMessageBox.information(self,"Snapshot verified",f"{r['source_name']}\n{r['files']} files • {r['total_bytes']:,} bytes\nIntegrity check passed.")
  except Exception as e:self._error("Snapshot invalid",e)
 def _restore_backup(self):
  p,_=QFileDialog.getOpenFileName(self,"Choose snapshot","","ZIP (*.zip)")
  if not p:return
  d=QFileDialog.getExistingDirectory(self,"Choose empty restore folder",str(Path.home()))
  if not d:return
  try: QMessageBox.information(self,"Restore complete",tools.restore_workspace_snapshot(p,d))
  except Exception as e:self._error("Restore failed",e)
 def _dependencies(self):
  p,_=QFileDialog.getOpenFileName(self,"Open mission asset workspace",str(self._root()),"JSON (*.json)")
  if not p:return
  try:
   from modules.mission_asset_workspace import load_workspace
   r=tools.build_asset_dependency_report(load_workspace(p)); self.last_dependencies=r
   rows=[{"mission":x["mission"],"asset":x["asset"],"category":x["category"],"exists":"Yes" if x["exists"] else "MISSING","size":x["size"]} for x in r["rows"]]
   self._fill(rows,["mission","asset","category","exists","size"])
   self.status.setText(f"{r['assignment_count']} assignments • {r['unique_assets']} unique • {r['missing_count']} missing.")
  except Exception as e:self._error("Dependency report failed",e)
 def _dependency_export(self):
  if not self.last_dependencies: QMessageBox.information(self,"No report","Build a dependency report first."); return
  p,_=QFileDialog.getSaveFileName(self,"Export dependencies","asset_dependencies.csv","CSV (*.csv)")
  if p:
   try: tools.export_dependency_csv(self.last_dependencies,p); QMessageBox.information(self,"Exported",p)
   except Exception as e:self._error("Export failed",e)
 def _journal(self):
  try:
   d=tools.save_project_journal(self._root()/".igi_project_journal.json",self.entry.toPlainText(),self.category.currentText())
   self.entry.clear(); self.status.setText(f"Journal saved locally • {len(d['entries'])} entries.")
  except Exception as e:self._error("Journal failed",e)
 def _checklist_export(self):
  try:
   r=tools.build_release_checklist(self._root()); p,_=QFileDialog.getSaveFileName(self,"Export checklist","release_checklist.md","Markdown (*.md)")
   if p:
    lines=["# Release Checklist","",f"Project: {r['project']}","",f"Completion: {r['passed']}/{r['total']}",""]
    lines += [f"- [{'x' if x['passed'] else ' '}] {x['label']}" for x in r["checks"]]
    Path(p).write_text("\n".join(lines)+"\n",encoding="utf-8"); QMessageBox.information(self,"Exported",p)
  except Exception as e:self._error("Export failed",e)
