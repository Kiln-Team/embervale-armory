"""The Noon Lion's cloak, embroidered: dark red wool, sun gold thread, a torn hem of long flames. python fine/cloak.py fine/noon_lion noon_lion"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "..", "kit3"))
from cloak3 import *  # noqa
cloak(ME, (.150, .016, .018), (.420, .050, .045), (.98, .74, .30), lambda line, dot: None, (.110, .012, .014), (.330, .038, .034), seed=5, dirt=.25, cut=points(((.34, .04, .035), (.66, .12, .04), (.92, .42, .10), (1.0, .78, .32)), (1.0, .80, .38), 11, fat=.78, deep=.20, start=.74, rows=2, rib=False))
