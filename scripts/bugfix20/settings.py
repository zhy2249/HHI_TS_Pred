"""Edit here on the build host / Slurm login node. Entry scripts take no arguments."""
import os
from pathlib import Path


def available_build_jobs():
    cpus = len(os.sched_getaffinity(0))
    allocated = os.environ.get("SLURM_CPUS_PER_TASK", "")
    if allocated.isdecimal() and int(allocated) > 0:
        return min(cpus, int(allocated))
    return cpus


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parent.parent                # zhy_HHI/HHI
EXPERIMENT_NAME = "test_bugfix20_LB_CE"
SERVER_RUN_ROOT = REPOSITORY.parent.parent / "zhy"  # sibling of zhy_HHI
TEMPLATE = REPOSITORY / "scripts" / "test_europe_5x"
PROGRAMS = REPOSITORY / "bin" / EXPERIMENT_NAME
RUNS = SERVER_RUN_ROOT / EXPERIMENT_NAME        # one child directory per method
BUILD_CACHE = REPOSITORY / "build" / "bugfix20"
BUILD_JOBS = available_build_jobs()            # auto, a positive integer for -jN, or None for bare make -j
INPUTS = None                                  # None uses sourcedir from Update2.txt
SUBMIT_LIMIT_WAIT_HOURS = 48                    # per point, only an explicit Slurm submit-quota rejection
