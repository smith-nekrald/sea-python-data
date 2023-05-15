""" This module is responsible for data generation.
The main structure for filling is InputData, introduced in input_data.py.
Generation configuration is described in config.py.
"""

import sys
import pathlib

__author__: str = 'nekrald'
_file_path: pathlib.Path = pathlib.Path(__file__)
sys.path.append(str(_file_path.absolute().parent))
sys.path.append(str(_file_path.absolute().parent.parent))
sys.path.append(str(_file_path.absolute().parent.parent.parent))

