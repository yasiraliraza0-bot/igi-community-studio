from modules.creator_toolkit import (
 scan_workspace, compare_assets, plan_batch_rename, apply_batch_rename,
 create_workspace_snapshot, inspect_workspace_snapshot, restore_workspace_snapshot,
 build_asset_dependency_report, build_release_checklist, save_project_journal,
 export_workspace_portfolio,
)

def test_scan_compare_and_portfolio(tmp_path):
 a=tmp_path/"a.txt"; a.write_text("same"); b=tmp_path/"b.txt"; b.write_text("same")
 assert scan_workspace(tmp_path)["count"]==2
 assert compare_assets(a,b)["same_hash"]
 assert export_workspace_portfolio(tmp_path,tmp_path.parent/"portfolio.md")["report"]["count"]==2

def test_batch_rename_preview_and_apply(tmp_path):
 (tmp_path/"old_one.txt").write_text("1")
 plan=plan_batch_rename(tmp_path,"old","new")
 assert not (tmp_path/"new_one.txt").exists()
 assert apply_batch_rename(plan)==1
 assert (tmp_path/"new_one.txt").exists()

def test_batch_rename_collision_rejected(tmp_path):
 (tmp_path/"old.txt").write_text("a"); (tmp_path/"new.txt").write_text("b")
 try: plan_batch_rename(tmp_path,"old","new"); assert False
 except FileExistsError: pass

def test_snapshot_integrity_and_restore(tmp_path):
 src=tmp_path/"src"; src.mkdir(); (src/"a.txt").write_text("payload")
 z=tmp_path/"backup.zip"; create_workspace_snapshot(src,z)
 assert inspect_workspace_snapshot(z)["files"]==1
 dst=tmp_path/"restored"; restore_workspace_snapshot(z,dst)
 assert (dst/"a.txt").read_text()=="payload"

def test_restore_refuses_nonempty_target(tmp_path):
 src=tmp_path/"src"; src.mkdir(); z=tmp_path/"backup.zip"; create_workspace_snapshot(src,z)
 dst=tmp_path/"dst"; dst.mkdir(); (dst/"keep").write_text("yes")
 try: restore_workspace_snapshot(z,dst); assert False
 except ValueError: pass

def test_dependency_report(tmp_path):
 (tmp_path/"used.bin").write_bytes(b"x")
 w={"asset_root":str(tmp_path),"missions":[{"name":"A","assets":[{"path":"used.bin"},{"path":"missing.bin"}]},{"name":"B","assets":[{"path":"used.bin"}]}]}
 r=build_asset_dependency_report(w)
 assert r["missing_count"]==1 and r["shared_assets"]["used.bin"]==["A","B"]

def test_release_checklist_and_journal(tmp_path):
 (tmp_path/"README.md").write_text("docs")
 assert build_release_checklist(tmp_path)["checks"][0]["passed"]
 assert len(save_project_journal(tmp_path/"journal.json","Decision","Decision")["entries"])==1
