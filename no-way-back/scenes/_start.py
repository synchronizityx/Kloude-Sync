"""Import path and everything a scene script needs."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nwbr import *
from nwbr.cli import options
