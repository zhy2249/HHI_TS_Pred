"""Regression tests for the fixed-anchor panel. No codec/video/real Slurm job runs."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "scripts/bugfix20"
sys.path.insert(0, str(BUNDLE))
import build
import panel
import package_server
import pss
import settings
import submit

SAMPLE = Path(os.environ.get("PSS_TEST_TEMPLATE", ROOT / "scripts/test_europe_5x"))
requires_site = unittest.skipUnless((SAMPLE / "Simulator").is_file(), "set PSS_TEST_TEMPLATE to the licensed PSS sample")


class PanelTests(unittest.TestCase):
    def test_groups_entries_and_coverage(self):
        self.assertEqual(len(panel.MODES), len(set(panel.MODES.values())))
        self.assertEqual(len(panel.MODES), 20)
        self.assertEqual(len(set(map(panel.macro, panel.MODES))), 20)
        self.assertNotIn("current", panel.MODES.values())
        self.assertEqual(len(panel.POINTS) * len(panel.MODES), 560)
        entry = ROOT / "scripts/run_bugfix20_LB_CE.sh"
        self.assertTrue(os.access(entry, os.X_OK))
        self.assertEqual(subprocess.run([str(entry), "unexpected"], capture_output=True).returncode, 2)
        for name in panel.MODES:
            p = BUNDLE / f"submit_{name}.sh"
            self.assertTrue(os.access(p, os.X_OK))
            self.assertIn(f"submit_{name}\n", p.read_text())
            self.assertEqual(subprocess.run([str(p), "unwanted"], capture_output=True).returncode, 2)

    def test_nonexpert_selection_and_retired_launchers(self):
        current = set(panel.MODES)
        retired = {"R9-9", "R10-3", "R11-2", "R12-1", "R12-3", "R12-4", "R12-11", "R15-16"}
        self.assertTrue(retired.isdisjoint(current))
        self.assertFalse(any(n.startswith(("R10-", "R11-", "R12-")) for n in current))
        self.assertNotIn("R9-10", current)
        self.assertIn("R9-3", current)
        wrappers = {p.stem[len("submit_"):] for p in BUNDLE.glob("submit_*.sh")}
        self.assertEqual(wrappers, current | {"all", "group_1", "group_2", "group_3", "group_4"})
        # Overlaying a package can leave an obsolete shell launcher on the server.
        for name in retired:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "unknown method/group"):
                submit.entry("submit_" + name)
            with self.assertRaisesRegex(ValueError, "outside panel"):
                build.build([name])
        with patch.object(build, "build") as dispatch:
            for i in range(1, 5):
                submit.entry(f"build_group_{i}")
            self.assertEqual([call.args[0] for call in dispatch.call_args_list],
                             [list(panel.MODES)[i:i+5] for i in range(0, 20, 5)])

    def test_compiled_macro_defaults_for_all_20(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            original = (ROOT / build.HEADER).read_text()
            preselected = build.variant_header(original, "R13-2")
            for h in ("CommonDef.h", "CommonSimdCfg.h", "TypeDef.h", "TsFixedPrediction.h",
                      "StandardizedMathFunctions.h", "version.h.in"):
                shutil.copyfile(ROOT / "source/Lib/CommonLib" / h, path / h)
            (path / "version.h").write_text((path / "version.h.in").read_text().replace("${PROJECT_VERSION}", "1.0"))
            probe = path / "probe.cpp"
            shutil.copyfile(ROOT / "scripts/ts_fixed_mode_probe.cpp", probe)
            for name, mode in panel.MODES.items():
                with self.subTest(name=name):
                    header = build.variant_header(preselected, name)
                    self.assertEqual(header, build.variant_header(original, name))
                    (path / "TypeDef.h").write_text(header)
                    subprocess.run(["c++", "-std=c++17", "-I", str(path), str(probe), "-o", str(path / "probe")],
                                   capture_output=True, check=True)
                    panel.probe(path / "probe", mode)

    def test_auto_build_jobs_use_available_cpus(self):
        with patch("settings.os.sched_getaffinity", return_value=set(range(32))):
            for allocation, expected in (("", 32), ("12", 12), ("64", 32)):
                with self.subTest(allocation=allocation), patch.dict(os.environ, SLURM_CPUS_PER_TASK=allocation):
                    self.assertEqual(settings.available_build_jobs(), expected)

    def test_local_build_uses_copied_files_and_preserves_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "HHI"
            header = root / build.HEADER
            header.parent.mkdir(parents=True)
            header.write_text("#define JVET_BJUT_TS_FIXED_PREDICTOR 1\n#define JVET_BJUT_TS_R3_MODE 2\n"
                              "#define JVET_BJUT_TS_R6_MODE 0\n")
            original = header.read_bytes()
            (root / "cmake").mkdir()
            (root / "thirdparty").mkdir()
            (root / "CMakeLists.txt").write_text(
                "cmake_minimum_required(VERSION 3.17)\nproject(test CXX)\noption(NX2_BUILD_TS_TESTS \"test\" ON)\n"
                "if(NX2_BUILD_TS_TESTS)\nmessage(FATAL_ERROR \"test inputs are absent\")\nendif()\n"
                'set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${CMAKE_SOURCE_DIR}/bin/release")\n'
                "foreach(app EncoderApp DecoderApp parcat)\nadd_executable(${app} source/main.cpp)\nendforeach()\n")
            implementation = root / "source/main.cpp"
            implementation.write_text(
                '#include "Lib/CommonLib/TypeDef.h"\n#include <cstdio>\nint main(){const char *m = '
                'JVET_BJUT_TS_R3_MODE==1 ? "r3_risk_guard" : '
                '(JVET_BJUT_TS_R6_MODE==2 && JVET_BJUT_TS_R3_MODE==0) ? "r6_reject_nopred" : "wrong";\n'
                'std::printf("EXPERIMENT: TS_FIXED_PREDICTOR=%s; syntax=experimental-v1\\n'
                'TS predictor default: %s; selection: TypeDef.h default\\n",m,m);}\n')
            programs = root / "bin/panel"
            with patch.multiple(settings, REPOSITORY=root, PROGRAMS=programs, BUILD_CACHE=root / "build"), \
                    contextlib.redirect_stdout(io.StringIO()):
                with patch.object(subprocess, "run", wraps=subprocess.run) as calls:
                    with patch.object(settings, "BUILD_JOBS", 12):
                        build.build(["R3-1"])
                    with patch.object(settings, "BUILD_JOBS", None):
                        build.build(["R6-2"])
                args = [c.args[0][3:] for c in calls.call_args_list if c.args[0][:2] == ["cmake", "--build"]]
                self.assertEqual(args, [["--parallel", "12", "--target", *panel.APPS],
                                        ["--parallel", "--target", *panel.APPS]])
                source = build.LocalSource(root)
                for name in ("R3-1", "R6-2"):
                    record = panel.verify_programs(programs, name)
                    self.assertEqual(record["source"], "sha256:" + source.sha256)
                    self.assertNotIn("cfg_sha256", record)
                self.assertFalse((programs / "ctc").exists())
                self.assertFalse((root / "cfg").exists())
                self.assertEqual(header.read_bytes(), original)
                (header.parent / "version.h").write_text("generated")
                (root / "cfg").mkdir()
                (root / "cfg" / panel.BASE_CFG).write_text("arbitrary runtime settings\n")
                self.assertEqual(source.sha256, build.LocalSource(root).sha256)
                binaries = [programs / n / "EncoderApp" for n in ("R3-1", "R6-2")]
                timestamps = [p.stat().st_mtime_ns for p in binaries]
                with patch.object(settings, "BUILD_JOBS", 2):
                    build.build(["R3-1", "R6-2"])
                self.assertEqual(timestamps, [p.stat().st_mtime_ns for p in binaries])
                implementation.write_text(implementation.read_text() + "\n// copied server edit\n")
                self.assertNotEqual(source.sha256, build.LocalSource(root).sha256)
                with self.assertRaisesRegex(ValueError, "source changed during copy"):
                    source.snapshot(Path(tmp) / "staging")
                with self.assertRaisesRegex(ValueError, "different source"):
                    build.build(["R3-1"])
                self.assertEqual(header.read_bytes(), original)

    def test_missing_diagnostics_in_older_cmake(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in ("source", "cmake", "thirdparty"):
                (root / rel).mkdir()
            (root / "CMakeLists.txt").write_text("add_executable(Probe EXCLUDE_FROM_ALL scripts/probe.cpp)\n")
            with self.assertRaisesRegex(ValueError, "scripts/probe.cpp.*CMakeLists.txt"):
                build.LocalSource(root)

    def test_export_rollback_and_site_files(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            output = Path(tmp) / "dist/bugfix20"

            def fixture(stage):
                (stage / "settings.py").write_text("INPUTS = None\n")
                (stage / "SHA256SUMS").write_text(package_server.checksums(stage))

            with patch.object(package_server, "copy_release", side_effect=fixture):
                package_server.package(output)
                old_inode = output.stat().st_ino
                rename = Path.rename

                def fail_publish(path, target):
                    if path.name == output.name and target == output:
                        raise OSError("interrupted publication")
                    return rename(path, target)

                with patch.object(Path, "rename", fail_publish), self.assertRaisesRegex(OSError, "interrupted"):
                    package_server.package(output)
                self.assertEqual(output.stat().st_ino, old_inode)
                previous = output.with_name(".bugfix20.previous")
                output.rename(previous)
                package_server.package(output)
                self.assertFalse(previous.exists())

                (output / "__pycache__").mkdir()
                (output / "__pycache__/settings.cpython-310.pyc").touch()
                package_server.package(output)
                (output / "settings.py").write_text("INPUTS = '/site/yuv'\n")
                with self.assertRaisesRegex(ValueError, "local changes"):
                    package_server.package(output)
                self.assertEqual((output / "settings.py").read_text(), "INPUTS = '/site/yuv'\n")
                (output / "settings.py").write_text("INPUTS = None\n")
                live_run = output / "zhy" / settings.EXPERIMENT_NAME / "R3-1"
                live_run.mkdir(parents=True)
                with self.assertRaisesRegex(ValueError, "local changes"):
                    package_server.package(output)
                self.assertTrue(live_run.is_dir())

    def test_summary_requires_28_unique_passing_curves(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "chart.csv"
            rows = [p.replace("_Q", ".Q") + ".ecm.lb" for p in sorted(panel.POINTS)]
            rows[0] += ",12,30,31,32,1,1,2,2,pass"
            rows[1] += ",12,30,31,32,1,1,2,2,MD5 mismatch"
            path.write_text("\n".join(rows))
            self.assertEqual(len(panel.result_points(path)), 1)
            path.write_text("\n".join(rows[1:]))
            with self.assertRaisesRegex(ValueError, "incomplete CE"):
                panel.result_points(path)
            path.write_text("\n".join(rows + [rows[0]]))
            with self.assertRaisesRegex(ValueError, "duplicate"):
                panel.result_points(path)

    def test_native_seq_parser_uses_active_or_commented_half_only(self):
        src = "[Main]\norder=1\n"
        for i, (seq, frames) in enumerate(panel.SEQUENCES.items()):
            prefix = "#" if i % 2 else ""
            for line in (f"[{seq}]", f'cfg="-c cfg/{panel.BASE_CFG}"', f"framecount={frames}", "mem=1000"):
                src += prefix + line + "\n"
        head, out = pss.split_ini(src)
        self.assertEqual(out.count("framecount="), 7)
        self.assertNotIn("framecount", head)
        with self.assertRaises(ValueError):
            pss.split_ini(src.replace("framecount=250", "framecount=500"))
        with self.assertRaises(ValueError):
            pss.split_ini(src.replace("mem=1000", "qps=[37]\nmem=1000", 1))


class NativeSchedulingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="bf20-test-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.programs = self.root / "programs"
        self.runs = self.root / "jobs"
        inputs = self.root / "yuv"
        scheduler = self.root / "scheduler"
        for p in (self.programs, inputs, scheduler):
            p.mkdir()
        self.ids = self.root / "ids"
        self.ids.touch()
        self.patch(settings, REPOSITORY=self.root, TEMPLATE=SAMPLE, RUNS=self.runs, INPUTS=inputs, PROGRAMS=self.programs)
        self.addCleanup(self.enter(patch.dict(os.environ, {
            "PATH": str(scheduler) + os.pathsep + os.environ["PATH"], "TS_FIXED_PREDICTOR": "current"})).stop)
        self.tool(scheduler / "squeue", f'cat "{self.root}/queue"')
        (self.root / "queue").touch()
        self.tool(scheduler / "sbatch", f'''
if [ -n "${{TS_FIXED_PREDICTOR-}}" ]; then exit 55; fi
if [ -e "{self.root}/fail-next" ]; then
  rm "{self.root}/fail-next"
  echo "sbatch: error: Batch job submission failed: Invalid account" >&2
  exit 1
fi
echo "$PWD/$1" >> "{self.ids}"
echo "Submitted batch job $(wc -l < "{self.ids}")"
''')
        ctc = self.programs / "ctc"
        for f in panel.CFG_FILES:
            dest = ctc / f
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "cfg" / f, dest)
            for line in dest.read_text().splitlines():
                if line.startswith("InputFile"):
                    p = inputs / line.split(":")[1].split("#")[0].strip()
                    with p.open("wb") as target:
                        target.truncate(512 * 1024 * 1024)  # sparse; only file metadata is accessed
        self.cfg = {f: panel.digest(ctc / f) for f in panel.CFG_FILES}
        for sub in ("source/Lib/CommonLib", "cmake", "thirdparty"):
            (self.root / sub).mkdir(parents=True)
        (self.root / build.HEADER).touch()
        (self.root / "CMakeLists.txt").touch()
        self.source = build.LocalSource(self.root)
        tree = build.tree_digest({**self.source.files, **{"cfg/" + f: h for f, h in self.cfg.items()}})
        panel.write_json(ctc / "manifest.json", self.cfg)
        panel.write_json(self.programs / "build.json", dict(source="sha256:" + tree, source_tree_sha256=tree,
                         build_id="fixture", flags=[], cfg_sha256=self.cfg))

    def enter(self, patcher):
        patcher.start()
        return patcher

    def patch(self, mod, **kwargs):
        self.addCleanup(self.enter(patch.multiple(mod, **kwargs)).stop)

    @staticmethod
    def tool(path, body):
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o755)

    def make_programs(self, name):
        directory = self.programs / name
        directory.mkdir()
        mode = panel.MODES[name]
        for app in panel.APPS:
            self.tool(directory / app, f'''[ "$1" = "-h" ] || exit 90
echo "EXPERIMENT: TS_FIXED_PREDICTOR={mode}; syntax=experimental-v1"
echo "TS predictor default: {mode}; selection: TypeDef.h default"''')
        k, v = panel.macro(name)
        panel.write_json(directory / "manifest.json", dict(panel.read_json(self.programs / "build.json"),
                         method=name, mode=mode, macro={k: v}, sha256={a: panel.digest(directory / a) for a in panel.APPS}))

    def use_site_configs(self):
        site = self.root / "template"
        for rel in pss.SITE_FILES:
            dest = site / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(SAMPLE / rel, dest)
        for rel in panel.CFG_FILES:
            dest = site / "LBeu2/cfg" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.programs / "ctc" / rel, dest)
        self.patch(settings, TEMPLATE=site)
        return site / "LBeu2/cfg"

    @requires_site
    def test_template_only_submission_and_deferred_encoder_cfg(self):
        cfg = self.use_site_configs()
        shutil.rmtree(self.programs / "ctc")
        tree = self.source.sha256
        panel.write_json(self.programs / "build.json", dict(source="sha256:" + tree, source_tree_sha256=tree,
                         build_id="fixture", flags=[]))
        for name in ("R3-1", "R6-2"):
            self.make_programs(name)
        main = cfg / panel.BASE_CFG
        main.unlink()
        with contextlib.redirect_stdout(io.StringIO()):
            submit.entry("submit_R3-1")
        run = self.runs / "R3-1"
        plan = panel.read_json(run / "plan.json")
        self.assertEqual(len(plan["jobs"]), 28)
        self.assertIsNone(plan["identity"]["cfg"][panel.BASE_CFG])
        self.assertEqual(os.readlink(run / "LBeu2/cfg" / panel.BASE_CFG), str(main))
        self.assertFalse((self.root / "cfg").exists())
        main.write_text("# supplied by the site before execution\n")
        submit.verify_plan(run, plan)
        with contextlib.redirect_stdout(io.StringIO()):
            submit.entry("submit_R3-1")
            submit.entry("submit_R6-2")
        self.assertEqual(len(self.ids.read_text().splitlines()), 56)
        snapshot = self.runs / "R6-2/LBeu2/cfg" / panel.BASE_CFG
        self.assertFalse(snapshot.is_symlink())
        self.assertEqual(snapshot.read_bytes(), main.read_bytes())
        self.assertEqual(panel.read_json(run / "plan.json"), plan)
        link = run / "LBeu2/cfg" / panel.BASE_CFG
        link.unlink()
        link.symlink_to(snapshot)
        with self.assertRaisesRegex(ValueError, "configuration link changed"):
            submit.verify_plan(run, plan)

    @requires_site
    def test_site_settings_override_legacy_bundle_and_missing_sequence_is_named(self):
        cfg = self.use_site_configs()
        self.make_programs("R3-1")
        self.runs.mkdir()
        main = cfg / panel.BASE_CFG
        main.write_text("# site LB settings\n")
        run, plan = submit.prepare("R3-1")
        self.assertEqual((run / "LBeu2/cfg" / panel.BASE_CFG).read_bytes(), main.read_bytes())
        self.assertEqual(plan["identity"]["cfg"][panel.BASE_CFG], panel.digest(main))
        main.write_text("# changed site settings\n")
        with self.assertRaisesRegex(ValueError, "changed program/template/input identity"):
            submit.prepare("R3-1")
        missing = "per-sequence/Johnny.cfg"
        (cfg / missing).write_bytes(b"")
        (self.programs / "ctc" / missing).unlink()
        with self.assertRaisesRegex(ValueError, "PSS needs sequence metadata.*LBeu2/cfg/per-sequence/Johnny.cfg"):
            submit.prepare("R3-1")
        self.assertEqual(self.ids.stat().st_size, 0)

    @requires_site
    def test_20_native_grids_submit_resume_and_independent_csv(self):
        built = []

        def build_one(names, source):
            self.assertIs(source, self.source)
            self.assertEqual(names, [list(panel.MODES)[len(built)]])
            self.assertEqual(len(self.ids.read_text().splitlines()), len(built) * 28)
            self.make_programs(names[0])
            built.append(names[0])

        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(build, "LocalSource", return_value=self.source) as snapshot, \
                    patch.object(build, "build", side_effect=build_one):
                submit.entry("submit_all")
            snapshot.assert_called_once()
            self.assertEqual(built, list(panel.MODES))
            with patch.object(build, "build", side_effect=AssertionError("prebuilt panel rebuilt")):
                submit.entry("submit_all")
        lines = self.ids.read_text().splitlines()
        self.assertEqual(len(lines), 560)
        jobnames = {next(x for x in Path(line).read_text().splitlines() if x.startswith("#SBATCH --job-name"))
                    for line in lines}
        self.assertEqual(len(jobnames), 560)
        for name in panel.MODES:
            run = self.runs / name
            self.assertIn("accepted=28/28 result_pass=0/28", submit.status(run))
            self.assertEqual(len(panel.read_json(run / "plan.json")["jobs"]), 28)
            self.assertTrue((run / "prepare.txt").is_file())
            self.assertFalse((run / "LBeu").exists())

    @requires_site
    def test_partial_build_only_compiles_missing_methods(self):
        group = list(panel.MODES)[:5]
        existing = {group[0], group[3]}
        for name in existing:
            self.make_programs(name)
        built = []

        def build_missing(names, source):
            self.assertIs(source, self.source)
            name, = names
            self.assertNotIn(name, existing)
            self.assertEqual(len(self.ids.read_text().splitlines()), group.index(name) * len(panel.POINTS))
            self.make_programs(name)
            built.append(name)

        with contextlib.redirect_stdout(io.StringIO()), patch.object(build, "LocalSource", return_value=self.source), \
                patch.object(build, "build", side_effect=build_missing):
            submit.entry("submit_group_1")
        self.assertEqual(built, [name for name in group if name not in existing])
        self.assertEqual(len(self.ids.read_text().splitlines()), len(group) * len(panel.POINTS))

    @requires_site
    def test_source_preflight_and_local_plan_identity(self):
        empty = self.root / "empty-source"
        with patch.object(settings, "REPOSITORY", empty), contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaisesRegex(FileNotFoundError, "CMakeLists.txt"):
            submit.entry("submit_all")
        self.assertFalse(self.runs.exists())
        name = "R3-1"
        self.make_programs(name)
        digest = "a" * 64
        for p in (self.programs / "build.json", self.programs / name / "manifest.json"):
            panel.write_json(p, dict(panel.read_json(p), source="sha256:" + digest, source_tree_sha256=digest))
        self.runs.mkdir()
        _, plan = submit.prepare(name)
        self.assertEqual(plan["identity"]["source"], "sha256:" + digest)
        with contextlib.redirect_stdout(io.StringIO()), patch.object(settings, "REPOSITORY", ROOT), \
                patch.object(build, "LocalSource", return_value=self.source), \
                self.assertRaisesRegex(ValueError, "different source"):
            submit.entry("submit_" + name)
        self.assertEqual(self.ids.stat().st_size, 0)

    @requires_site
    def test_partial_submission_and_unconfirmed_receipt(self):
        name = "R9-3"
        self.make_programs(name)
        self.runs.mkdir()
        run, plan = submit.prepare(name)
        keys = plan["order"]
        path = run / "receipts.json"
        # Point 0 had a durable receipt. An explicit controller rejection at point 1 can be retried.
        panel.write_json(path, {keys[0]: dict(state="accepted", job=plan["jobs"][keys[0]]["job"], id="999")})
        (self.root / "fail-next").touch()
        with self.assertRaisesRegex(ValueError, "unconfirmed"):
            submit.send(run, plan)
        self.assertEqual(panel.read_json(path)[keys[1]]["state"], "rejected")
        chart = run / "AJ2017_2.csv"
        passed = keys[2].replace("_Q", ".Q") + ".ecm.lb"
        chart.write_text(chart.read_text().replace(passed + "\n", passed + ",12,30,31,32,1,1,2,2,pass\n"))
        before = chart.read_bytes()
        # A connection cut between sbatch and recording the ID must stay unresolved until reconciled.
        record = panel.read_json(path)
        with self.assertRaisesRegex(ValueError, "without a submission record"):
            submit.send(run, plan)
        record[keys[2]] = dict(state="accepted", job=plan["jobs"][keys[2]]["job"], id="998")
        record[keys[1]]["state"] = "submitting"
        panel.write_json(path, record)
        with self.assertRaisesRegex(ValueError, "ambiguous prior submission"):
            submit.send(run, plan)
        (self.root / "queue").write_text("987_0|" + plan["jobs"][keys[1]]["job"] + "\n")
        self.assertEqual(submit.prepare(name)[1], plan)
        submit.send(run, plan)
        self.assertEqual(panel.read_json(path)[keys[1]]["id"], "987")
        self.assertEqual(len(self.ids.read_text().splitlines()), 25)
        self.assertEqual(chart.read_bytes(), before)

    @requires_site
    def test_quota_retry(self):
        self.make_programs("R3-1")
        self.runs.mkdir()
        run, plan = submit.prepare("R3-1")
        # Simulate the site's explicit submit limit once, then pass through to the mock controller.
        scheduler = self.root / "scheduler/sbatch"
        saved = scheduler.with_name("controller")
        scheduler.rename(saved)
        self.tool(scheduler, f'''if [ ! -e "{self.root}/quota-once" ]; then
touch "{self.root}/quota-once"
echo "sbatch: error: QOSMaxSubmitJobPerUserLimit"
echo "sbatch: error: Batch job submission failed: Job violates accounting/QOS policy"
exit 1
fi
exec "{saved}" "$@"''')
        with patch("submit.time.sleep") as sleep, contextlib.redirect_stdout(io.StringIO()):
            submit.send(run, plan)
        sleep.assert_called_once_with(60)
        self.assertEqual(len(self.ids.read_text().splitlines()), 28)

    def export_fixture(self):
        for name in panel.MODES:
            self.make_programs(name)
        output = self.root / "dist" / settings.EXPERIMENT_NAME
        with contextlib.redirect_stdout(io.StringIO()):
            package_server.package(output)
        return output

    def test_server_directory_copy_and_refresh(self):
        stale = self.programs / "R12-11"
        stale.mkdir()
        (stale / "EncoderApp").touch()
        output = self.export_fixture()
        with contextlib.redirect_stdout(io.StringIO()):
            package_server.package(output)
        project = output / "zhy_HHI/HHI"
        programs = project / "bin/test_bugfix20_LB_CE"
        helpers = project / "scripts/bugfix20"
        self.assertEqual({p.parent.name for p in programs.glob("*/EncoderApp")}, set(panel.MODES))
        self.assertFalse((programs / "R12-11").exists())
        self.assertFalse((helpers / "submit_R12-11.sh").exists())
        self.assertEqual(list((output / "zhy/test_bugfix20_LB_CE").iterdir()), [])
        self.assertTrue((project / "scripts/test_europe_5x").is_dir())
        self.assertEqual(list(output.rglob("Simulator")), [project / "scripts/test_europe_5x/Simulator"]
                         if (SAMPLE / "Simulator").is_file() else [])
        for forbidden in ("jobs", "*.yuv", "*.bin", "*.tar.gz"):
            self.assertFalse(list(output.rglob(forbidden)), forbidden)
        self.assertEqual((project / "scripts/run_bugfix20_LB_CE.sh").stat().st_mode & 0o111, 0o111)
        self.assertFalse(list(output.parent.glob("*.tar.gz")))

        deployed = self.root / "deployed"
        shutil.copytree(output, deployed)
        subprocess.run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=deployed, check=True)
        proc = subprocess.run([str(deployed / "zhy_HHI/HHI/scripts/bugfix20/status.sh")],
                              cwd=self.root, capture_output=True, text=True, check=True)
        self.assertEqual(proc.stdout.count(": unprepared"), len(panel.MODES))
        self.assertIn(str(deployed / "zhy/test_bugfix20_LB_CE"), proc.stdout)

        p = self.programs / "R9-3/manifest.json"
        mixed = panel.read_json(p)
        mixed["build_id"] = "other-machine"
        panel.write_json(p, mixed)
        with self.assertRaisesRegex(ValueError, "mixed build"):
            package_server.package(output)
        p.unlink()
        with self.assertRaisesRegex(ValueError, "missing methods: R9-3"):
            package_server.package(output)
        panel.verify_programs(programs, "R9-3")

    @requires_site
    def test_export_new_build_with_only_site_configs(self):
        cfg = self.use_site_configs()
        shutil.rmtree(self.programs / "ctc")
        identity, tree = self.source.manifest_identity({})
        panel.write_json(self.programs / "build.json", dict(source=identity, source_tree_sha256=tree,
                         build_id="fixture", flags=[]))
        main = cfg / panel.BASE_CFG
        main.write_text("# local site LB configuration\n")
        project = self.export_fixture() / package_server.PROJECT
        exported = project / "scripts/test_europe_5x/LBeu2/cfg"
        self.assertEqual(set(p.relative_to(exported).as_posix() for p in exported.rglob("*.cfg")), set(panel.CFG_FILES))
        self.assertEqual((exported / panel.BASE_CFG).read_bytes(), main.read_bytes())
        self.assertFalse((project / "cfg").exists())
        self.assertFalse((project / "bin" / settings.EXPERIMENT_NAME / "ctc").exists())

    @requires_site
    def test_transferred_folder_preflight(self):
        output = self.export_fixture()
        site = self.root / "deployed"
        shutil.copytree(output, site)
        scripts = site / "zhy_HHI/HHI/scripts"
        run_root = site / "zhy/test_bugfix20_LB_CE"
        with (scripts / "bugfix20/settings.py").open("a") as f:
            f.write(f"\nINPUTS = Path({str(self.root / 'yuv')!r})\n")
        proc = subprocess.run([str(scripts / "bugfix20/check_all.sh")], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.count("prepared=28 accepted=0/28"), len(panel.MODES))
        self.assertEqual(self.ids.stat().st_size, 0)
        self.assertEqual(len(list(run_root.glob("*/AJ2017_2.csv"))), 20)
        proc = subprocess.run([str(scripts / "run_bugfix20_LB_CE.sh")], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(self.ids.read_text().splitlines()), 560)
        for name in panel.MODES:
            plan = panel.read_json(run_root / name / "plan.json")
            self.assertEqual(plan["identity"]["program_dir"], str(scripts.parent / "bin/test_bugfix20_LB_CE" / name))

    @requires_site
    def test_collision_fk_grid_mutation_and_foreign_dir(self):
        name = "R3-1"
        self.make_programs(name)
        self.runs.mkdir()
        run = self.runs / name
        run.mkdir()
        (run / "do-not-reset.log").touch()
        with self.assertRaisesRegex(ValueError, "refusing reset"):
            submit.prepare(name)
        self.assertTrue((run / "do-not-reset.log").exists())
        self.patch(settings, RUNS=self.root / "jobs2")
        settings.RUNS.mkdir()
        run, plan = submit.prepare(name)
        first = plan["order"][0]
        (self.root / "queue").write_text("123|" + plan["jobs"][first]["job"] + "\n")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            submit.send(run, plan)
        j = run / "LBeu2/jobs.txt"
        j.write_text(j.read_text().replace("-o /dev/null", "-o rec.yuv", 1))
        with self.assertRaisesRegex(ValueError, "effective encoder"):
            submit.send(run, plan)
        (self.programs / name / "EncoderApp").write_text("bad binary")
        with self.assertRaisesRegex(ValueError, "checksum"):
            submit.prepare(name)
        self.assertEqual(self.ids.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
