"""Edit here on the build host / Slurm login node. Entry scripts take no arguments."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parent.parent                # zhy_HHI/HHI
EXPERIMENT_NAME = "test_bugfix20_LB_CE"
SERVER_RUN_ROOT = REPOSITORY.parent.parent / "zhy"  # sibling of zhy_HHI
TEMPLATE = REPOSITORY / "scripts" / "test_europe_5x"
PROGRAMS = REPOSITORY / "bin" / EXPERIMENT_NAME
RUNS = SERVER_RUN_ROOT / EXPERIMENT_NAME        # one child directory per method
BUILD_CACHE = REPOSITORY / "build" / "bugfix20"
BUILD_JOBS = 4                                 # one mode at a time, N compiler processes
INPUTS = None                                  # None uses sourcedir from Update2.txt
SUBMIT_LIMIT_WAIT_HOURS = 48                    # per point, only an explicit Slurm submit-quota rejection
