""" This package crawls data from Maersk web-site.
Essentially, the following web-page is used for
information about schedules:
https://my.maerskline.com/schedules/vesselresults

List of vessels is found on the page
https://www.maerskline.com/en-ca/social/vessel-overview

"""
import sys
import pathlib

__author__: str = 'nekrald'
_file_path: pathlib.Path = pathlib.Path(__file__)
sys.path.append(str(_file_path.absolute().parent))
sys.path.append(str(_file_path.absolute().parent.parent))
sys.path.append(str(_file_path.absolute().parent.parent.parent))
