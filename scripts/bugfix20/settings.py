"""Edit here on the build host / Slurm login node. Entry scripts take no arguments."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parent.parent                # only needed for building
TEMPLATE = HERE.parent / "test_europe_5x"       # original PSS root, read-only
PROGRAMS = HERE / "programs"                    # shared filesystem on compute nodes
RUNS = HERE / "jobs"                            # one independent copy per method
BUILD_CACHE = REPOSITORY / "build" / "bugfix20"
BUILD_JOBS = 4                                 # one mode at a time, N compiler processes
INPUTS = None                                  # None uses sourcedir from Update2.txt
SUBMIT_LIMIT_WAIT_HOURS = 48                    # per point, only an explicit Slurm submit-quota rejection
