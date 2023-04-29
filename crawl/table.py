

def extract_array_from_row(table_row, row_type = 'td'):
    """ Extracts 1D array from table row (table_row).
    Row tag is written in row_type.
    """
    data = table_row.findAll(row_type)
    entry = []
    for col in data:
        entry.append(col.text.replace('ø', 'o'))
    return entry


def extract_array_from_table(table):
    """
    Extracts 2D array from table.
    Returns header names and array.
    """
    array_data = []
    header = None
    for tr in table.find_all('tr'):
        if len(tr.findAll('th')) > 1:
            header = extract_array_from_row(tr, 'th')
        if len(tr.findAll('td')) > 1:
            entry = extract_array_from_row(tr)
            array_data.append(entry)
    return header, array_data


def extract_dict_from_table(table) -> dict:
    """ Uses 2-column table presented after schedule
    queries to extract more information about vessels.
    Works only for tables with two rows.
    """
    target = dict()
    for table_row in table.find_all('tr'):
        dd_entries = table_row.findAll('dd')
        dt_entries = table_row.findAll('dt')
        for value, name in zip(dd_entries, dt_entries):
            target[str(name.next_element)] = str(value.next_element)
    return target


