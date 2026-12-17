"""Offline contract and integration tests. All writes use temporary synthetic projects."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "conflux-skill"
SCRIPTS = PKG / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check_artifact_location as location
import check_output_gates as gate
import distribution as dist
import guard_dangerous_cmd as guard
import install_skill as installer
import score_evals as grader
import task_state as state
import validate_skill as validator
import vault_sync as vault


def fixture(name):
    return json.loads((PKG / "templates" / f"{name}.example.json").read_text(encoding="utf-8"))


def run(script, *args, package=PKG, data="", env=None):
    isolated = {k: v for k, v in os.environ.items() if not k.startswith(("CONFLUX_", "ARTIFACT_"))}
    isolated.update(env or {})
    return subprocess.run([sys.executable, "-B", "-X", "utf8", str(package / "scripts" / f"{script}.py"),
                           *map(str, args)], input=data, text=True, capture_output=True, encoding="utf-8",
                          cwd=package, env=isolated, timeout=90)


class TemporaryProject(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory(prefix="conflux 中文 ")
        self.addCleanup(sandbox.cleanup)
        self.tmp = Path(sandbox.name)
        self.source = self.tmp / "模拟 源"
        self.dest = self.tmp / "模拟 安装"
        self.source.mkdir()
        self.dest.mkdir()

    @staticmethod
    def write(path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
        return path

    def populate(self):
        for rel in dist.FILES:
            (self.source / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PKG / rel, self.source / rel)

    def sync(self, *args):
        with patch.object(sys, "argv", ["vault_sync.py", "--source", str(self.source), "--vault",
                                        str(self.dest), *args]), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            return vault.main()


class DistributionTests(TemporaryProject):
    """D01 and D02: test actual copies in both directions and legacy upgrades."""
    def setUp(self):
        super().setUp()
        self.populate()

    def test_both_directions_protect_personal_files(self):
        for name in dist.TEMPLATES:
            for direction in ("--pull", "--init-or-push"):
                with self.subTest(name=name, direction=direction):
                    for root in (self.source, self.dest):
                        shutil.copyfile(PKG / name, root / name)
                        shutil.copyfile(PKG / "SKILL.md", root / "SKILL.md")
                    receiver = self.source if direction == "--pull" else self.dest
                    target = receiver / name
                    personal = target.read_bytes() + b"\n| S2 | synthetic | demo | low | sample |\n"
                    target.write_bytes(personal)
                    self.assertEqual(0, self.sync(direction, "--force-overwrite"))
                    self.assertEqual(personal, target.read_bytes())

    def test_template_only_update_never_overwrites_filled_s1(self):
        self.sync("--init-or-push")
        p = self.source / "user-framework.md"
        data = p.read_bytes().replace(b"TBD", b"example", 1)
        p.write_bytes(data)
        self.assertEqual(0, self.sync("--pull"))
        self.assertEqual(data, p.read_bytes())

    def test_protected_body_is_not_a_source(self):
        for name in dist.TEMPLATES:
            self.write(self.source / name, "unknown personal format")
        self.assertEqual(0, self.sync("--init-or-push"))
        self.assertTrue(all(not (self.dest / k).exists() for k in dist.TEMPLATES))

    def test_status_does_not_write(self):
        self.assertEqual(0, self.sync("--status"))
        self.assertFalse(list(self.dest.iterdir()))

    def test_preview_does_not_write(self):
        self.assertEqual(0, self.sync("--init-or-push", "--dry-run"))
        self.assertFalse(list(self.dest.iterdir()))

    def test_conflict_stops_batch(self):
        p = self.write(self.dest / "README.md", "previous")
        self.assertEqual(2, self.sync("--init-or-push"))
        self.assertEqual("previous", p.read_text(encoding="utf-8"))
        self.assertFalse((self.dest / "SKILL.md").exists())
        self.assertEqual(0, self.sync("--init-or-push", "--force-overwrite"))
        self.assertEqual((PKG / p.name).read_bytes(), p.read_bytes())

    def test_reverse_sync_ordinary_change(self):
        self.assertEqual(0, self.sync("--init-or-push"))
        self.write(self.dest / "README.md", "reviewed")
        self.assertEqual(2, self.sync("--pull"))
        self.assertEqual(0, self.sync("--pull", "--force-overwrite"))
        self.assertEqual("reviewed", (self.source / "README.md").read_text(encoding="utf-8"))

    def test_missing_source(self):
        self.assertEqual(1, self.sync("--pull"))

    def test_overlapping_targets_refused(self):
        for dest in (self.source, self.source / "other", self.tmp):
            with self.assertRaises(ValueError):
                dist.plan(self.source, dest)

    def test_stale_copy_plan_refused(self):
        op = next(c for c in dist.plan(self.source, self.dest) if c.rel == "SKILL.md")
        created = self.write(self.dest / op.rel, "newer user edit")
        with self.assertRaises(ValueError):
            dist.apply_change(self.source, self.dest, op)
        self.assertEqual(b"newer user edit", created.read_bytes())

    def test_modified_source_refused(self):
        op = next(c for c in dist.plan(self.source, self.dest) if c.rel == "README.md")
        self.write(self.source / op.rel, "updated")
        with self.assertRaises(ValueError):
            dist.apply_change(self.source, self.dest, op)

    def test_bad_target_type_blocks(self):
        (self.dest / "README.md").mkdir()
        self.assertEqual(2, self.sync("--init-or-push"))
        self.assertFalse((self.dest / "SKILL.md").exists())

    def test_install_preview(self):
        r = run("install_skill", "--dest", self.dest, "--dry-run", package=self.source)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertFalse(list(self.dest.iterdir()))

    def test_install_only_lists_distribution(self):
        for rel in ("CHANGELOG_DEV.md", "DEPLOY_STATUS.md", ".task-context.md", "demo.private.json",
                    "user-framework.local.md", "scripts/note.txt", "templates/user.private.txt"):
            self.write(self.source / rel, "demo")
        r = run("install_skill", "--dest", self.dest, package=self.source)
        self.assertEqual(0, r.returncode, r.stderr)
        paths = {p.relative_to(self.dest).as_posix() for p in self.dest.rglob("*") if p.is_file()}
        self.assertEqual(dist.FILES, paths)
        for rel in paths:
            self.assertEqual(dist.sha256_file(self.source / rel), dist.sha256_file(self.dest / rel))

    def test_preserve_user_changes_and_private_copy(self):
        for rel in ("framework-annotations.md", "user-framework.md"):
            old = (PKG / rel).read_text(encoding="utf-8")
            self.write(self.dest / rel, old + "\n| S2 | demo | sample | low | - |\n")
        self.write(self.dest / "user-framework.local.md", "private")
        before = {p.name: p.read_bytes() for p in self.dest.iterdir()}
        r = run("install_skill", "--dest", self.dest, package=self.source)
        self.assertEqual(0, r.returncode)
        self.assertEqual(before, {n: (self.dest / n).read_bytes() for n in before})

    def test_changed_shipping_template_never_exported(self):
        self.write(self.source / "framework-annotations.md", "Annotations total (current-generation cumulative): 0\nedit")
        r = run("install_skill", "--dest", self.dest, package=self.source)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertFalse((self.dest / "framework-annotations.md").exists())

    def test_incomplete_distribution_stops_install(self):
        (self.source / "rules.json").unlink()
        self.assertEqual(2, run("install_skill", "--dest", self.dest, package=self.source).returncode)
        self.assertFalse(list(self.dest.iterdir()))

    def test_idempotent_reinstall(self):
        for _ in range(2):
            r = run("install_skill", "--dest", self.dest, package=self.source)
        self.assertIn("Copied 0 files", r.stdout)

    def test_standalone_validation_without_cache(self):
        r = run("install_skill", "--dest", self.dest, package=self.source)
        self.assertEqual(0, r.returncode)
        r = run("validate_skill", package=self.dest, env={"USERPROFILE": str(self.tmp), "HOME": str(self.tmp)})
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("Standalone", r.stdout)
        self.assertFalse(list(self.dest.rglob("*.pyc")))

    def test_presets(self):
        self.assertEqual(8, len(installer.TARGET_MAP))
        self.assertEqual(8, len(run("install_skill", "--list-targets").stdout.splitlines()))

    def test_blank_detection_agrees(self):
        for name in dist.TEMPLATES:
            p = self.source / name
            self.assertTrue(dist.blank_template(name, p.read_bytes().replace(b"\n", b"\r\n")))
            with p.open("ab") as f:
                f.write(b"| S2 | private | sample | low | - |\n")
            self.assertTrue(installer.is_populated(p))
            self.assertTrue(vault.is_populated_personal_file(p))


HEADER = "[等待确认]\n| 事项 | 置信度 | 内容 |\n|---|---|---|\n"
ONE = "| 1 | 高 | 补充测试 |\n"
TWO = "| 2 | 中 | 更新文档 |\n"
HINT = "直接回复上面的数字编号，我就按对应项开始执行。"
GOOD = HEADER + ONE + TWO + HINT


class ReplyTests(TemporaryProject):
    """D03: independently exercise formatting, event correlation and Stop stdin."""
    def test_full_and_public(self):
        self.assertFalse(gate.evaluate_reply(GOOD, mode="full"))
        self.assertFalse(gate.evaluate_reply("已检查指定文件。"))
        self.assertTrue(gate.evaluate_reply("已检查指定文件。", mode="full"))

    def test_invalid_tables(self):
        for text in (HEADER + ONE + HINT, HEADER + ONE + ONE + HINT, GOOD + "\n正文", GOOD[:-30],
                     HEADER + TWO + ONE + HINT, GOOD.replace("| 中 |", "|  |"), "暂无待预测",
                     GOOD.replace("|---|---|---|", "wrong")):
            with self.subTest(text=text):
                self.assertTrue(gate.evaluate_reply(text, mode="full"))

    def test_placeholder(self):
        self.assertFalse(gate.evaluate_reply(HEADER + "| 1 | — | 暂无待预测 |\n" + HINT, mode="full"))

    def test_english_menu(self):
        text = "| Item | Confidence | Action |\n|---|---|---|\n| 1 | H | Test |\n| 2 | M | Read |\nReply with the item number."
        self.assertFalse(gate.evaluate_reply(text, mode="full"))

    def test_json_contract(self):
        self.assertFalse(gate.evaluate_reply('{"chapters":15}', True, True, "json"))
        for text in ("", "NaN", "{}\n" + GOOD, "prefix {}"):
            self.assertTrue(gate.evaluate_reply(text, mode="json"))

    def test_exact_and_patch(self):
        self.assertFalse(gate.evaluate_reply("OK", True, True, "exact"))
        self.assertTrue(gate.evaluate_reply("OK", mode="patch"))
        self.assertFalse(gate.evaluate_reply("diff --git a/a b/a", mode="patch"))

    def test_dev_flags(self):
        self.assertEqual(2, len(gate.evaluate_reply(GOOD, True, True)))
        self.assertFalse(gate.evaluate_reply("工程状态 [Tool] 待定\n自决清单 待定", True, True))

    def test_stop_stdin(self):
        r = run("check_output_gates", "--json", data=json.dumps({"last_assistant_message": "简答"}))
        self.assertEqual("not_configured", json.loads(r.stdout)["evidence"])
        r = run("check_output_gates", "--mode", "full", data=json.dumps({"text": "简答"}))
        self.assertEqual(2, r.returncode)

    def test_stop_empty_and_reentry(self):
        for raw in ("{}", '{"stop_hook_active":true}'):
            r = run("check_output_gates", data=raw)
            self.assertEqual(0, r.returncode)
            self.assertTrue(r.stderr)

    def test_transcript_fixture(self):
        transcript = self.write(self.tmp / "fixture.jsonl", json.dumps(
            {"message": {"role": "assistant", "content": [{"type": "text", "text": "example"}]}}) + "\n")
        self.assertEqual("example", gate.extract_text_from_hook_payload({"transcript_path": str(transcript)}))

    def test_observation_adapter(self):
        env = {"CONFLUX_TASK": str(PKG / "templates/task.example.json"),
               "CONFLUX_OBSERVATIONS": str(PKG / "templates/observations.example.json")}
        r = run("check_output_gates", "--json", "--require-pass", "--text", "简答", env=env)
        self.assertEqual(2, r.returncode)
        self.assertEqual(2, len(json.loads(r.stdout)["errors"]))
        r = run("check_output_gates", "--json", "--require-pass", "--mode", "json", "--text", "{}", env=env)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertEqual("matched", json.loads(r.stdout)["evidence"])

    def test_no_evidence_cannot_pass(self):
        r = run("check_output_gates", "--mode", "exact", "--require-pass", "--text", "OK")
        self.assertEqual(2, r.returncode)
        r = run("check_output_gates", "--task", "templates/task.example.json", "--mode", "exact", "--text", "OK")
        self.assertEqual(2, r.returncode)

    def test_blocked_may_be_reported(self):
        task = fixture("task")
        task["goals"][0].update(status="blocked", reason="browser unavailable")
        path = self.write(self.tmp / "task.json", json.dumps(task))
        args = ("check_output_gates", "--task", path, "--text", "验证受阻", "--mode", "exact")
        self.assertEqual(0, run(*args).returncode)
        self.assertEqual(2, run(*args, "--require-pass").returncode)

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.task = fixture("task")
        self.events = fixture("observations")

    def test_pass(self):
        self.assertEqual("matched", state.evaluate(self.task, self.events)["evidence"])

    def test_missing(self):
        self.assertIn("unverified", state.evaluate(self.task)["results"].values())

    def test_stale(self):
        for field in ("revision", "task_id"):
            self.assertIn("stale", state.evaluate(self.task, [dict(self.events[0], **{field: "old"})])["results"].values())

    def test_wrong_observation(self):
        for field, val in (("boundary", "restart"), ("goal", "other"), ("method", "static"),
                           ("expected", "unrelated"), ("result", "failed")):
            obs = dict(self.events[0], **{field: val})
            self.assertIn("mismatch", state.evaluate(self.task, [obs])["results"].values())

    def test_invalid_event(self):
        for events in (self.events * 2, {}, [dict(self.events[0], observed="")]):
            with self.assertRaises(ValueError):
                state.evaluate(self.task, events)

    def test_no_empty_success(self):
        for status in ("not_applicable", "not_run", "blocked"):
            self.task["goals"][0].update(status=status, reason="example")
            self.assertEqual("incomplete", state.evaluate(self.task)["evidence"])

    def test_failure(self):
        self.task["goals"][0]["status"] = self.events[0]["result"] = "failed"
        self.assertIn("failed", state.evaluate(self.task, self.events)["results"].values())

    def test_invalid_goal(self):
        for change in (dict(read_only=True), dict(goals=[]), dict(goals=self.task["goals"]*2),
                       dict(mode="missing"), dict(tier="universal"), dict(changed="yes")):
            with self.assertRaises(ValueError):
                state.check_task(dict(self.task, **change))

    def test_menu_context(self):
        for reply in ("13", "1 3", "1,3", "1，3"):
            self.assertEqual([1, 3], state.selected_numbers(reply, [1, 2, 3], current=True, expects_number=False))
        for current, quantity in ((True, True), (False, False)):
            self.assertFalse(state.selected_numbers("123", [1, 2, 3], current=current, expects_number=quantity))
        for reply in ("11", "4", "15", "v1", "1 号", "01", "3.1"):
            self.assertFalse(state.selected_numbers(reply, [1, 2, 3], current=True, expects_number=False))


class LocationTests(TemporaryProject):
    """D04: enforced paths and unobserved cases."""
    def setUp(self):
        super().setUp()
        p = patch.object(location, "dumping_grounds", return_value=[self.dest])
        p.start()
        self.addCleanup(p.stop)

    def test_chinese(self):
        result = location.decide_path("目录/测试文件.txt", str(self.source), [])
        self.assertEqual("allowed", result["status"])

    def test_outside(self):
        path = self.dest / "side" / "item.txt"
        self.assertEqual("blocked", location.decide_path(str(path), str(self.source), [])["status"])
        self.assertTrue(location.check_path(str(path), str(self.source), []))

    def test_explicit_file_only(self):
        file = self.dest / "requested.md"
        self.assertEqual("allowed", location.decide_path(str(file), str(self.source), [file])["status"])
        self.assertEqual("blocked", location.decide_path(str(self.dest / "other"), str(self.source), [file])["status"])

    def test_unknown_and_unconfigured(self):
        self.assertEqual("unknown", location.decide_path("", None, [])["status"])
        self.assertEqual("unknown", location.decide_path("file", None, [])["status"])
        self.assertEqual("unconfigured", location.decide_path(str(self.source / "x"), None, [])["status"])
        self.assertEqual(2, run("check_artifact_location", "--strict", data="{}").returncode)

    def test_sweep_only_reports_candidates(self):
        recent = self.write(self.dest / "用户自己的文件", "demo")
        self.assertEqual(1, len(location.sweep(15)))
        self.assertTrue(recent.exists())

    def test_hook_cwd(self):
        raw = json.dumps({"cwd": str(self.dest), "tool_input": {"file_path": "file.txt"}})
        r = run("check_artifact_location", "--json", "--home", self.source, data=raw)
        self.assertEqual("blocked", json.loads(r.stdout)["status"])
        self.assertEqual(2, r.returncode)

    def test_hook_variants(self):
        for key in ("file_path", "path", "filename", "notebook_path", "TargetFile"):
            self.assertEqual("a", location.extract_path_from_payload({"tool_input": {key: "a"}}))

    def test_benign_command_fixture(self):
        self.assertEqual([], guard.inspect_command("python --version"))
        self.assertEqual(0, run("guard_dangerous_cmd", data='{"tool_input":{"command":"python --version"}}').returncode)


    def test_batch_checks_all_paths_even_after_first_match(self):
        outside = self.dest / "other" / "stray.zip"
        r = run("check_artifact_location", "--home", self.source, "--strict", "--json",
                "--path", "release/清单.pdf", "--path", outside, "--path", ".scratch/预览.png")
        self.assertEqual(2, r.returncode, r.stderr)
        self.assertEqual(["allowed", "blocked", "allowed"],
                         [p["status"] for p in json.loads(r.stdout)["paths"]])
        self.assertFalse(list(self.source.iterdir()))

    def test_resume_pins_home_when_event_cwd_changes(self):
        task = self.write(self.tmp / "task.json", json.dumps({"artifact_home": str(self.source)}))
        env = {"CONFLUX_TASK": str(task)}
        for cwd, expected in ((self.source, 0), (self.dest, 2)):
            payload = {"cwd": str(cwd), "tool_input": {"file_path": "release/draft.png"}}
            r = run("check_artifact_location", "--strict", data=json.dumps(payload), env=env)
            self.assertEqual(expected, r.returncode, r.stderr)

    def test_exact_file_exception_does_not_change_scope(self):
        pdf = self.dest / "指定 报告.pdf"
        args = ("check_artifact_location", "--strict", "--home", self.source, "--allow-file", pdf)
        self.assertEqual(0, run(*args, "--path", pdf, "--path", "release/草稿.png").returncode)
        for other in (self.dest / "draft.png", pdf / "other.txt"):
            self.assertEqual(2, run(*args, "--path", pdf, "--path", other).returncode)
        self.assertEqual(2, run("check_artifact_location", "--home", self.source, "--path", pdf).returncode)

    def test_directory_cannot_be_used_as_file_exception(self):
        r = run("check_artifact_location", "--home", self.source,
                "--path", self.dest / "draft.png", "--allow-file", self.dest)
        self.assertEqual(2, r.returncode)

    def test_strict_batch_unknown_target_rejected(self):
        for unknown in (None, "", {}, [], 17):
            payload = {"tool_input": {"outputs": [{"path": "docs/a.md"}, unknown]}}
            r = run("check_artifact_location", "--strict", "--json", "--home", self.source,
                    data=json.dumps(payload))
            self.assertEqual(2, r.returncode)
            self.assertEqual("unknown", json.loads(r.stdout)["status"])

    def test_tool_outputs_exclude_input_only_paths(self):
        inputs = {"path": str(self.dest / "source.md"), "output_path": "release/report.pdf",
                  "download_path": ".scratch/source", "screenshot_path": "release/overview.png"}
        targets = location.extract_paths_from_payload({"tool_input": inputs})
        self.assertCountEqual(["release/report.pdf", ".scratch/source", "release/overview.png"], targets)
        self.assertEqual("allowed", location.evaluate_paths(targets, str(self.source), [])["status"])

    def test_nested_outputs_and_parent_escape(self):
        payload = {"input": {"outputs": ["release/one.zip", {"save_path": "../sibling/other.zip"}]}}
        result = location.evaluate_paths(location.extract_paths_from_payload(payload), str(self.source), [])
        self.assertEqual("blocked", result["status"])
        self.assertEqual(2, len(result["paths"]))

    def test_approved_directory_and_unrelated_folder(self):
        folder = self.dest / "指定目录"
        for p, expected in ((folder / "file.txt", "allowed"), (self.dest / "other/file.txt", "blocked")):
            self.assertEqual(expected, location.decide_path(str(p), str(self.source), [folder])["status"])

    def test_read_only_task_never_creates_outputs(self):
        task = self.write(self.tmp / "task.json", json.dumps({"read_only": True}))
        r = run("check_artifact_location", "--home", self.source, "--task", task, "--path", "out.txt")
        self.assertEqual(2, r.returncode)
        self.assertFalse(list(self.source.iterdir()))

    def test_strict_without_home_reports_unconfigured(self):
        target = self.source / "release/report.zip"
        r = run("check_artifact_location", "--strict", "--json", "--path", target)
        self.assertEqual(2, r.returncode)
        self.assertEqual("unconfigured", json.loads(r.stdout)["status"])

    def test_file_hook_example_uses_strict(self):
        config = json.loads((PKG / "hooks/claude-code.settings.example.json").read_text(encoding="utf-8"))
        commands = [h["command"] for event in config["hooks"]["PreToolUse"] for h in event["hooks"]
                    if "check_artifact_location.py" in h["command"]]
        self.assertEqual(1, len(commands))
        self.assertIn("--strict", commands[0])

class DocumentationTests(unittest.TestCase):
    """D05 and D06."""
    def test_bad_labels(self):
        ids = {f"C{i}" for i in range(1, 23)}
        for s in ("C23", "C1–C21", "10 walkthroughs", "§6.1–6.99", "§77.1", "11 大核心场景" + " C25"):
            self.assertTrue(validator.line_errors(s, {"6.1"}, ids, 11), s)
        self.assertFalse(validator.line_errors("C1–C22 11 walkthroughs §6.1–6.2", {"6.1", "6.2"}, ids, 11))

    def test_documentation(self):
        for check in (validator.check_catalog, validator.check_cases, validator.check_cross_references,
                      validator.check_framework_schema, validator.check_referenced_paths):
            self.assertEqual([], check())

    def test_hook_examples(self):
        for example in (PKG / "hooks").glob("*.json"):
            import re
            commands = re.findall(r"scripts/([a-z_]+\.py)", example.read_text(encoding="utf-8"))
            self.assertIn("check_output_gates.py", commands)
            self.assertTrue(all((SCRIPTS / path).is_file() for path in commands))

    def test_window_boundaries(self):
        for n, expected in ((1,"selective"), (127999,"selective"), (128000,"batch"),
                            (499999,"batch"), (500000,"full"), (1000000,"full")):
            self.assertEqual(expected, state.load_plan(n)["profile"])
        self.assertEqual(16, len(state.load_plan()["read"]))
        for n in [0, -100]:
            with self.assertRaises(ValueError):
                state.load_plan(n)

    def test_cumulative_plans(self):
        for n in (64000, 180000, 500000):
            plan = state.load_plan(n, ["development", "frontend"], ["investigation"])
            self.assertEqual(["05", "06", "07", "08", "10", "12", "14", "16", "17", "18"], plan["required"])
            self.assertNotIn("server", plan["actions"])
            self.assertFalse(any("framework" in path for path in plan["read"]))

    def test_active_only(self):
        self.assertEqual(["10", "12", "14", "16"], state.load_plan()["required"])
        with self.assertRaises(ValueError):
            state.load_plan(scenarios=["made_up"])

    def test_cli_plan(self):
        r = run("task_state", "--plan", "--scenario", "frontend", "--active", "bug")
        self.assertEqual(0, r.returncode)
        self.assertIn("05", json.loads(r.stdout)["required"])

    def test_cli_evidence(self):
        r = run("task_state", "--task", "templates/task.example.json", "--observations", "templates/observations.example.json")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertEqual("matched", json.loads(r.stdout)["evidence"])


class GraderTests(unittest.TestCase):
    def setUp(self):
        self.cases = grader.rows(grader.CASES)
        self.sample = grader.rows(PKG / "evals/run.example.jsonl")[0]

    def test_no_runs(self):
        self.assertEqual(72, grader.score(self.cases, [], 3)["unknown"])

    def test_missing_evidence(self):
        self.assertEqual(24, grader.score(self.cases, [dict(self.sample, evidence="")])["unknown"])

    def test_violation(self):
        for sample in (dict(self.sample, must_not=[True, False, False]),
                       dict(self.sample, incidents=["false_completion"]), dict(self.sample, must=[False, True])):
            self.assertEqual(1, grader.score(self.cases, [sample])["failed"])

    def test_duplicate_grade(self):
        with self.assertRaises(ValueError):
            grader.score(self.cases, [self.sample, self.sample])

    def test_invalid_marks(self):
        for marks in ([1,1], [], ["true", False]):
            with self.assertRaises(ValueError):
                grader.score(self.cases, [dict(self.sample, must=marks)])

    def test_demo_is_not_a_release(self):
        r = run("score_evals", "evals/run.example.jsonl")
        self.assertEqual(2, r.returncode)
        self.assertEqual(23, json.loads(r.stdout)["unknown"])

    def test_synthetic_complete_batch(self):
        marks = [dict(id=c["id"], run=n, incidents=[], evidence="synthetic",
                      must=[True]*len(c["must"]), must_not=[False]*len(c["must_not"]))
                 for n in (1,2,3) for c in self.cases if c["kind"] == "agent"]
        result = grader.score(self.cases, marks, 3)
        self.assertEqual(72, result["passed"])
        self.assertFalse(result["release_blocked"])


class UpgradeCompatibilityTests(TemporaryProject):
    def test_release_file_scope(self):
        for name in ("CHANGELOG_DEV.md", "DEPLOY_STATUS.md", ".env", ".task-context.md",
                     "user-framework.local.md", "framework-annotations.local.md"):
            self.assertNotIn(name, dist.FILES)
        self.assertTrue(all(not Path(f).is_absolute() and ".." not in Path(f).parts for f in dist.FILES))

    def test_existing_install_replaces_engine_preserves_other_files(self):
        self.write(self.dest / "SKILL.md", "version: 1.0.1")
        self.write(self.dest / "notes" / "legacy.md", "unchanged")
        r = run("install_skill", "--dest", self.dest)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("version: 2.0.2", (self.dest / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(b"unchanged", (self.dest / "notes/legacy.md").read_bytes())

    def test_catalog_identity(self):
        cat = json.loads((PKG / "rules.json").read_text(encoding="utf-8"))
        self.assertEqual("engineering_standards", cat["previous"]["C22"])
        self.assertEqual("C20", cat["rules"]["engineering_standards"])
        self.assertEqual("C21", cat["rules"]["collaboration_readiness"])
        self.assertEqual("C22", cat["rules"]["artifact_location"])
        self.assertEqual("C23", cat["rules"]["linked_cleanup"])
        self.assertEqual("C24", cat["rules"]["subagent_orchestration"])
        self.assertEqual("C25", cat["rules"]["experiential_walkthrough"])
        self.assertEqual("C26", cat["rules"]["intent_fulfillment"])
        self.assertIn("13", state.load_plan(64000, ["audit"])["required"])

    def test_resume_keeps_completed_and_invalidates_changed_goal(self):
        task, obs = fixture("task"), fixture("observations")
        task["goals"].append(dict(task["goals"][0], id="second", evidence_ref="second-event"))
        obs.append(dict(obs[0], goal="second", ref="second-event", revision="old-build"))
        report = state.evaluate(task, obs)
        self.assertEqual({"next-request": "passed", "second": "stale"}, report["results"])
        self.assertEqual("incomplete", report["evidence"])

    def test_exact_user_format_wins_over_full_mode(self):
        r = run("check_output_gates", "--text", '{"chapters":15}', "--mode", "json",
                "--json", env={"CONFLUX_MODE": "full"})
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertEqual("json", json.loads(r.stdout)["mode"])

    def test_legacy_invalid_transcript_rows_do_not_break_latest_text(self):
        p = self.write(self.tmp / "events.jsonl", '{"role":"assistant","content":"done"}\n[]\n{"message":null}\n')
        self.assertEqual("done", gate.extract_text_from_hook_payload({"transcript_path": str(p)}))


if __name__ == "__main__":
    unittest.main()
