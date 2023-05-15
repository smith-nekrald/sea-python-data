""" Implements methods for making MarketData and corresponding IO.
MarketData entity corresponds to a single sampled evaluation trajectory.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

import sys
import pathlib

__author__: str = 'nekrald'
_file_path: pathlib.Path = pathlib.Path(__file__)
sys.path.append(str(_file_path.absolute().parent))
sys.path.append(str(_file_path.absolute().parent.parent))
sys.path.append(str(_file_path.absolute().parent.parent.parent))

