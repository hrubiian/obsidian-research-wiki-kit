import os
import sys

# make `import wiki` work — wiki.py lives at the repo root, one level up
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
