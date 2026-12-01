"""Regression tests for the fixed-anchor panel. No codec/video/real Slurm job runs."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tarfile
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

SAMPLE = Path(os.environ.get("PSS_TEST_TEMPLATE", ROOT / "tmp/test_B_unfinished/test_europe_5x"))


class PanelTests(unittest.TestCase):
    def test_groups_entries_and_coverage(self):
        self.assertEqual(len(panel.MODES), len(set(panel.MODES.values())))
        self.assertEqual(len(panel.MODES), 20)
        self.assertEqual(len(set(map(panel.macro, panel.MODES))), 20)
        self.assertNotIn("current", panel.MODES.values())
        self.assertEqual(len(panel.POINTS) * len(panel.MODES), 560)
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
            original = build.git("show", f"{panel.SOURCE}:{build.HEADER}").decode()
            for h in ("CommonDef.h", "CommonSimdCfg.h", "TypeDef.h", "TsFixedPrediction.h",
                      "StandardizedMathFunctions.h", "version.h.in"):
                (path / h).write_bytes(build.git("show", f"{panel.SOURCE}:source/Lib/CommonLib/{h}"))
            (path / "version.h").write_text((path / "version.h.in").read_text().replace("${PROJECT_VERSION}", "1.0"))
            probe = path / "probe.cpp"
            probe.write_bytes(build.git("show", f"{panel.SOURCE}:scripts/ts_fixed_mode_probe.cpp"))
            for name, mode in panel.MODES.items():
                with self.subTest(name=name):
                    (path / "TypeDef.h").write_text(build.variant_header(original, name))
                    subprocess.run(["c++", "-std=c++17", "-I", str(path), str(probe), "-o", str(path / "probe")],
                                   capture_output=True, check=True)
                    panel.probe(path / "probe", mode)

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


@unittest.skipUnless((SAMPLE / "Simulator").is_file(), "set PSS_TEST_TEMPLATE to the licensed PSS sample")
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
        self.patch(settings, TEMPLATE=SAMPLE, RUNS=self.runs, INPUTS=inputs, PROGRAMS=self.programs)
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
        panel.write_json(ctc / "manifest.json", self.cfg)
        panel.write_json(self.programs / "build.json", dict(source=panel.SOURCE, build_id="fixture", flags=[], cfg_sha256=self.cfg))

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
        panel.write_json(directory / "manifest.json", dict(method=name, mode=mode, macro={k: v},
                         source=panel.SOURCE, build_id="fixture", flags=[], cfg_sha256=self.cfg, sha256={a: panel.digest(directory / a) for a in panel.APPS}))

    def test_20_native_grids_submit_resume_and_independent_csv(self):
        for name in panel.MODES:
            self.make_programs(name)
        with contextlib.redirect_stdout(io.StringIO()):
            submit.entry("check_all")
            self.assertEqual(self.ids.stat().st_size, 0)
            submit.entry("submit_all")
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

    def test_quota_retry_and_server_package(self):
        for name in panel.MODES:
            self.make_programs(name)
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
        stale = self.programs / "R12-11"
        stale.mkdir()
        (stale / "EncoderApp").touch()
        output = self.root / "server.tar.gz"
        with contextlib.redirect_stdout(io.StringIO()):
            package_server.package(output)
        with tarfile.open(output) as archive:
            files = archive.getnames()
            self.assertEqual({Path(f).parent.name for f in files if f.endswith("/EncoderApp")}, set(panel.MODES))
            self.assertFalse(any("/R12-11/" in f or f.endswith("/submit_R12-11.sh") for f in files))
            self.assertTrue(all("Simulator" not in f and "/jobs/" not in f and not f.endswith(".yuv") for f in files))
            self.assertEqual(archive.getmember("bugfix20/submit_all.sh").mode & 0o111, 0o111)
        p = self.programs / "R9-3/manifest.json"
        mixed = panel.read_json(p)
        mixed["build_id"] = "other-machine"
        panel.write_json(p, mixed)
        with self.assertRaisesRegex(ValueError, "mixed build"):
            panel.verify_programs(self.programs, "R9-3")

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
