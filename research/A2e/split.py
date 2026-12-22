"""Separate adaptive price ceiling once pair waste is positive."""
import os
from grid import solve, inputs, FIELDS

s,g=inputs()
FIELDS.extend(['origin','merges','ceiling','cuts'])
solve('split'+os.environ['LIMIT'],s,g,36,0,205)
