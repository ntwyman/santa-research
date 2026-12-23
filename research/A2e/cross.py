"""No early pairs. Any unused room at 1173 remains available to the head."""
from grid import solve, inputs, FIELDS

s,g=inputs()
FIELDS.extend(['origin','merges'])
solve('cross',s,g,36,0,195)
