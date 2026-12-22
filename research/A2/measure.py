"""Report in-container CPU time, including all waited-for descendants."""

import resource
import subprocess
import sys
import time

start = time.monotonic()
rc = subprocess.call(sys.argv[1:])
r = resource.getrusage(resource.RUSAGE_CHILDREN)
print("wall %.4f CPU %.4f rc %d" % (time.monotonic() - start,
      time.process_time() + r.ru_utime + r.ru_stime, rc), file=sys.stderr)
sys.exit(rc)
