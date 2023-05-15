""" API for processing crawled tables. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Any
from typing import Tuple
from typing import List
from typing import Optional
from typing import Dict


def extract_array_from_row(table_row: Any, row_type: str = 'td') -> List[str]:
    """ Extracts 1D array from table row (table_row).
    Row tag is written in row_type.

    Args:
        table_row: A table row from crawled table.
        row_type: Type of the table row.

    Returns:
        The extracted array.
    """
    data: List[Any] = table_row.findAll(row_type)
    entry: List[str] = list()

    col: Any
    for col in data:
        entry.append(col.text.replace('ø', 'o'))
    return entry


def extract_array_from_table(table: Any) -> Tuple[List[str], List[List[str]]]:
    """ Extracts 2D array from table.

    Args:
        table: The crawled table to process.

    Returns:
        Tuple with header names and array with row content arrays.
    """
    array_data: List[List[str]] = list()
    header: Optional[List[str]] = None

    tr: Any
    for tr in table.find_all('tr'):
        if len(tr.findAll('th')) > 1:
            header = extract_array_from_row(tr, 'th')
        if len(tr.findAll('td')) > 1:
            entry: List[str] = extract_array_from_row(tr)
            array_data.append(entry)
    return header, array_data


def extract_dict_from_table(table: Any) -> Dict[str, str]:
    """ Uses 2-column table presented after schedule
    queries to extract more information about vessels.
    Works only for tables with two rows.

    Args:
        table: The crawled table to process.

    Returns:
        Dictionary with vessel information.
    """
    target: Dict[str, str] = dict()

    table_row: Any
    for table_row in table.find_all('tr'):
        dd_entries: List[Any] = table_row.findAll('dd')
        dt_entries: List[Any] = table_row.findAll('dt')
        value: Any; name: Any
        for value, name in zip(dd_entries, dt_entries):
            target[str(name.next_element)] = str(value.next_element)

    return target


