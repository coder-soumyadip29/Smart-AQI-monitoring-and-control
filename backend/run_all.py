"""One command to start the simulator AND the AI engine:  python run_all.py"""
import subprocess
import sys
import time

procs = [subprocess.Popen([sys.executable, "simulator.py"]),
         subprocess.Popen([sys.executable, "run_ai_engine.py"])]
try:
    while all(p.poll() is None for p in procs):
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    for p in procs:
        p.terminate()
