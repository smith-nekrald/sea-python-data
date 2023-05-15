""" This package crawls data from Maersk web-site. Essentially, the following web-page
is used for information about schedules: https://my.maerskline.com/schedules/vesselresults

List of vessels is found on the page
https://www.maerskline.com/en-ca/social/vessel-overview

The data structures are specified in maersk_data.py.
Crawling is performed in crawl.py.
The file table.py specifies API related to parsing crawled tables.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2016
# (c) Smith School of Business, 2023

import sys
import pathlib

__author__: str = 'nekrald'
_file_path: pathlib.Path = pathlib.Path(__file__)
sys.path.append(str(_file_path.absolute().parent))
sys.path.append(str(_file_path.absolute().parent.parent))
sys.path.append(str(_file_path.absolute().parent.parent.parent))
