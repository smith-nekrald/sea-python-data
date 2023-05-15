""" This module is responsible for data generation.
The main structure for filling is InputData, introduced in input_data.py.
Input-Output for InputData is implemented in input_io.py.
Generation configuration is described in config.py.
Randomness is precomputed in random_container.py.
Building entry point is input_builder.py.
Maersk-specific data building is implemented in maersk_builder.py.
Common for artificial and maersk methods are in common_bulder.py
The most granular-level routines are available in input_logic.py.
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

