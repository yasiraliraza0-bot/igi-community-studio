"""Advanced mission creation suite: ten planning and QA tools."""
import json
from pathlib import Path
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QFileDialog,
 QMessageBox,QTableWidget,QTableWidgetItem,QHeaderView,QPlainTextEdit,QFormLayout,QLineEdit,QComboBox)
from modules.mission_map import load_map, save_map
from modules import mission_creation_suite as suite

class MissionCreationSuiteDialog(QDialog):
 def __init__(self,parent=None,suggested_folder=None):
  super().__init__(parent); self.suggested=Path(suggested_folder or Path.home()/"IGI-Designs")
  self.data=None; self.current_path=None; self.validation_report=None
  self.setWindowTitle("Advanced Mission Creation Suite"); self.resize(1120,760)
  root=QVBoxLayout(self); title=QLabel("ADVANCED MISSION CREATION SUITE  •  DESIGN / REVIEW / EXPORT")
  title.setObjectName("SectionTitle"); root.addWidget(title)
  row=QHBoxLayout(); self.path_label=QLabel("No mission map loaded")
  self.path_label.setWordWrap(True); row.addWidget(self.path_label,1)
  b=QPushButton("Open Mission JSON…"); b.clicked.connect(self.open_map); row.addWidget(b); root.addLayout(row)
  self.tabs=QComboBox(); self.tabs.addItems(["Mission Health","Connectivity Audit","Objective Coverage","Auto Layout","Create Variant","Batch Map Validator","Compare Maps","Mission Dossier","Validation Export"])
  self.tabs.currentIndexChanged.connect(self._panel); root.addWidget(self.tabs)
  self.panel=QVBoxLayout(); root.addLayout(self.panel,1)
  self.status=QLabel("Open a mission-map JSON document to use the tools.")
  self.status.setWordWrap(True); self.status.setObjectName("MetricNote"); root.addWidget(self.status)
  self._panel(0)
 def _clear(self):
  while self.panel.count():
   item=self.panel.takeAt(0)
   if item.widget(): item.widget().deleteLater()
   elif item.layout():
    while item.layout().count():
     sub=item.layout().takeAt(0)
     if sub.widget(): sub.widget().deleteLater()
 def _panel(self,index):
  self._clear()
  if index==0:
   self._button("1. Generate Mission Health Report",self.health)
   self._table(["Metric","Value"])
  elif index==1:
   self._button("2. Audit Zone Connectivity",self.connectivity)
   self._table(["Check","Result"])
  elif index==2:
   self._button("3. Analyze Objective Coverage",self.objectives)
   self._table(["ID","Objective","Status","Category","Zone"])
  elif index==3:
   form=QFormLayout(); self.columns=QComboBox(); self.columns.addItems(["2","3","4","5"])
   form.addRow("Grid columns",self.columns); self.panel.addLayout(form)
   self._button("4. Preview Auto Layout",self.preview_layout)
   self._button("Save Arranged Copy…",self.save_arranged)
   self._table(["Zone","X","Y"])
  elif index==4:
   form=QFormLayout(); self.variant_title=QLineEdit(); self.variant_title.setPlaceholderText("e.g. Night Variant — Draft")
   form.addRow("New variant title",self.variant_title); self.panel.addLayout(form)
   self._button("5. Create Independent Variant…",self.variant)
  elif index==5:
   self._button("6. Validate All Mission JSON Files in Folder…",self.batch_validate)
   self._table(["File","Status","Title","Zones","Issues"])
   self._button("Export Validation CSV…",self.validation_csv)
  elif index==6:
   self._button("7. Compare This Map with Another…",self.compare)
   self._table(["Property","Current Map","Other Map"])
  elif index==7:
   self._button("8. Export Mission Dossier as HTML…",self.dossier)
  else:
   self._button("9. Export Last Batch Validation CSV…",self.validation_csv)
   self.panel.addWidget(QLabel("10. Every loaded map also receives the shared structural validation check before reports, comparisons, layout changes or exports."))
   self._button("Run Structural Validation",self.validate_current)
 def _button(self,label,fn):
  b=QPushButton(label); b.clicked.connect(fn); self.panel.addWidget(b)
 def _table(self,headers):
  t=QTableWidget(0,len(headers)); t.setHorizontalHeaderLabels(headers)
  t.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch)
  t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers); self.panel.addWidget(t,1); self.table=t
 def _need(self):
  if self.data is None: raise ValueError("Open a mission map first.")
  return self.data
 def _fill(self,rows,keys):
  self.table.setRowCount(len(rows))
  for i,r in enumerate(rows):
   for j,k in enumerate(keys): self.table.setItem(i,j,QTableWidgetItem(str(r.get(k,""))))
 def _show(self,title,text):
  QMessageBox.information(self,title,text); self.status.setText(text)
 def open_map(self):
  p,_=QFileDialog.getOpenFileName(self,"Open mission map",str(self.suggested),"JSON (*.json)")
  if not p:return
  try:
   self.data=load_map(p); self.current_path=str(Path(p).resolve())
   self.path_label.setText(self.current_path); self.status.setText("Mission map loaded and structurally valid.")
  except Exception as e: QMessageBox.warning(self,"Cannot open mission map",str(e))
 def health(self):
  try:
   r=suite.build_mission_health_report(self._need())
   rows=[{"metric":k,"value":v} for k,v in [("Title",r["title"]),("Zones",r["zone_count"]),("Connections",r["connection_count"]),("Objectives",r["objective_count"]),("Completed",r["completed_objectives"]),("Ready",r["ready_objectives"]),("Objective progress",str(r["progress_percent"])+"%"),("Zone types",r["zone_types"])]]
   self._fill(rows,["metric","value"]); self.status.setText("Mission health report generated.")
  except Exception as e: QMessageBox.warning(self,"Health report failed",str(e))
 def connectivity(self):
  try:
   r=suite.build_connectivity_report(self._need())
   rows=[{"check":k.replace("_"," ").title(),"result":v} for k,v in r.items()]
   self._fill(rows,["check","result"]); self.status.setText("Connectivity audit complete. Review any unreachable or isolated zones.")
  except Exception as e: QMessageBox.warning(self,"Connectivity audit failed",str(e))
 def objectives(self):
  try:
   r=suite.build_objective_coverage_report(self._need()); self._fill(r["rows"],["id","title","status","category","zone"])
   self.status.setText(f"{r['assigned']} assigned • {r['unassigned']} unassigned • {r['by_status']}")
  except Exception as e: QMessageBox.warning(self,"Objective report failed",str(e))
 def preview_layout(self):
  try:
   self.arranged=suite.auto_arrange_map(self._need(),int(self.columns.currentText()))
   self._fill(self.arranged["zones"],["name","x","y"]); self.status.setText("Auto-layout preview only. Original map has not been changed.")
  except Exception as e: QMessageBox.warning(self,"Layout failed",str(e))
 def save_arranged(self):
  if not hasattr(self,"arranged"): self.preview_layout()
  if not hasattr(self,"arranged"): return
  p,_=QFileDialog.getSaveFileName(self,"Save arranged copy",str(self.suggested/"mission_arranged.json"),"JSON (*.json)")
  if not p:return
  try: save_map(self.arranged,p); self._show("Arranged copy saved","Saved a separate arranged mission map. Original file unchanged.")
  except Exception as e: QMessageBox.warning(self,"Save failed",str(e))
 def variant(self):
  try:
   variant=suite.clone_map_variant(self._need(),self.variant_title.text())
   p,_=QFileDialog.getSaveFileName(self,"Save mission variant",str(self.suggested/"mission_variant.json"),"JSON (*.json)")
   if not p:return
   save_map(variant,p); self._show("Variant created","Independent variant saved. The source mission map was not changed.")
  except Exception as e: QMessageBox.warning(self,"Variant failed",str(e))
 def batch_validate(self):
  p=QFileDialog.getExistingDirectory(self,"Choose folder containing mission JSON files",str(self.suggested))
  if not p:return
  try:
   self.validation_report=suite.validate_map_folder(p); self._fill(self.validation_report["files"],["file","status","title","zones","issues"])
   self.status.setText(f"{self.validation_report['valid']} valid • {self.validation_report['invalid']} invalid or unreadable.")
  except Exception as e: QMessageBox.warning(self,"Batch validation failed",str(e))
 def validation_csv(self):
  if not self.validation_report: QMessageBox.information(self,"No report","Run batch validation first."); return
  p,_=QFileDialog.getSaveFileName(self,"Export validation report","mission_validation.csv","CSV (*.csv)")
  if p:
   try: suite.export_validation_csv(self.validation_report,p); self.status.setText("Validation report exported: "+p)
   except Exception as e: QMessageBox.warning(self,"Export failed",str(e))
 def compare(self):
  p,_=QFileDialog.getOpenFileName(self,"Choose comparison mission map",str(self.suggested),"JSON (*.json)")
  if not p:return
  try:
   other=load_map(p); r=suite.compare_mission_maps(self._need(),other)
   rows=[{"property":k,"current":r["first"].get(k,""),"other":r["second"].get(k,"")} for k in ("zones","connections","objectives")]
   rows += [{"property":"Same zone names","current":r["same_zone_names"],"other":""},{"property":"Same objective titles","current":r["same_objectives"],"other":""}]
   self._fill(rows,["property","current","other"]); self.status.setText("Mission map comparison complete.")
  except Exception as e: QMessageBox.warning(self,"Comparison failed",str(e))
 def dossier(self):
  try:
   p,_=QFileDialog.getSaveFileName(self,"Export mission dossier",str(self.suggested/"mission_dossier.html"),"HTML (*.html)")
   if p: self._show("Dossier exported",suite.export_mission_dossier(self._need(),p))
  except Exception as e: QMessageBox.warning(self,"Dossier export failed",str(e))
 def validate_current(self):
  try:
   from modules.mission_map import validate_map
   issues=validate_map(self._need())
   self._show("Mission validation","Valid mission map." if not issues else "\n".join(issues))
  except Exception as e: QMessageBox.warning(self,"Validation failed",str(e))
