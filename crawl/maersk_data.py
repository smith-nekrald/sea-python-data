""" Introduces classes for data storage. Also provides methods for pickling and unpickling data. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from __future__ import annotations

from typing import Dict
from typing import Any
from typing import List
from typing import BinaryIO
from typing import Set

import logging
import pickle
import os
import matplotlib.pyplot as plt

from datetime import datetime


def _make_date_from_string(date_string: str) -> datetime:
    """ Converts string to datetime object.

    Args:
        date_string: The string to parse.

    Returns:
        Date parsed from string.
    """
    date_object: datetime = datetime.strptime(date_string, '%d %b %Y, %H:%M')
    return date_object


class ScheduleEntry:
    """ Describes each entry in schedule.

    Attributes:
        port: The name of the port where vessel stays.
        terminal: The name of the terminal where vessel stays.
        arrival: The date of arrival.
        voyage: Voyage information.
        departure: The date of departure.
    """

    def __init__(self, info_entry: List[Any]) -> None:
        """ Direct initialization from info_entry obtained via Beautiful Soup.

        Args:
            info_entry: The crawled entry to use.
        """
        self.port: str = str(info_entry[0]).strip()
        self.terminal: str = str(info_entry[1]).strip()
        self.arrival: datetime = _make_date_from_string(str(info_entry[2]).strip())
        self.voyage: str = str(info_entry[3]).strip()
        self.departure: datetime = _make_date_from_string(str(info_entry[4]).strip())

    def __eq__(self, other: ScheduleEntry) -> bool:
        """ Equality comparison operator.

        Args:
            other: Another schedule entry to compare with.

        Returns:
            True if the entries are equal, False otherwise.
        """
        return (self.port == other.port and self.terminal == other.terminal and
                self.arrival == other.arrival and self.departure == other.departure and
                self.voyage == other.voyage)

    def __ne__(self, other: ScheduleEntry) -> bool:
        """ Non-equality operator.

        Args:
            other: Another schedule entry to compare with.

        Returns:
            True if entries are not equal, False otherwise.
        """
        return not self.__eq__(other)

    def __str__(self) -> str:
        """ Exports main attributes to human-readable string.

        Returns:
            The produced string.
        """
        return ("port: " + self.port + ", terminal: " + self.terminal +
                ", voyage: " + self.voyage + ", arrival " + str(self.arrival) +
                ", departure: " + str(self.departure) + ".")

    def __repr__(self) -> str:
        """ Exports main attributes to human-readable string.

        Returns:
            The produced string.
        """
        return self.__str__()


class CrawlData:
    """ Contains data crawled from Maersk.

    Attributes:
        vessel_info_done: Progress flag. If True, the mining is ready, otherwise the mining is in progress.
        last_vessel_index: The index of the last vessel.
        vessel_field_names: List with vessel dictionary fields.
        array_vessel_data: List with nested lists, each containing vessel description according to
            fields in vessel_field_names.
        dict_vessel_data: Dictionary mapping vessel id to dict-like description.
        schedules_data: Information about mined schedules.
    """
    def __init__(self) -> None:
        """ Starting initialization suitable for further crawling. """
        self.vessel_info_done: bool = False
        self.last_vessel_index: int = -1
        self.vessel_field_names: List[str] = list()
        self.array_vessel_data: List[List[str]] = list()
        # Dictionary: vessel_id --> dictionary field -> info.
        self.dict_vessel_data: Dict[str, Dict[str, Any]] = dict()
        # Dictionary: vessel_id -->  sequence of ScheduleEntry.
        self.schedules_data: Dict[str, List[ScheduleEntry]] = dict()


def export_crawled(crawl_data: CrawlData, file_name: str) -> None:
    """ Pickles crawl_data to file with address file_name.

    Args:
        crawl_data: The structure to pickle.
        file_name: The name of file to export the structure.
    """
    if os.path.exists(file_name):
        os.remove(file_name)
    export_file: BinaryIO = open(file_name, "wb")
    pickle.dump(crawl_data, export_file, -1)


def import_crawled(file_path: str) -> CrawlData:
    """ Imports previously pickled CrawlData from file.

    Args:
        file_path: Path to the file with stored CrawlData.

    Returns:
        The loaded object.
    """
    import_file: BinaryIO = open(file_path, "rb")
    crawl_data: CrawlData = pickle.load(import_file)
    return crawl_data


def filter_data(crawl_data: CrawlData) -> None:
    """ Removes empty ports from crawled data.

    Args:
        crawl_data: The CrawlData to filer.
    """

    vessel_id: str; schedule: List[ScheduleEntry]; entry: ScheduleEntry
    for vessel_id, schedule in crawl_data.schedules_data.items():
        crawl_data.schedules_data[vessel_id] = [entry for entry in schedule if entry.port != '']

    vessel_id: str; vessel_dict: Dict[str, Any]
    for vessel_id, vessel_dict in crawl_data.dict_vessel_data.items():
        name: str; value: Any
        for name, value in vessel_dict.items():
            if type(value) is str:
                if name.find("TEU") != -1:
                    value = value.strip()
                    if value != '':
                        vessel_dict[name] = int(value)
                    else:
                        vessel_dict[name] = None


def crawled_data_analysis(crawl_data: CrawlData, plot_teu_hist: bool, export_ports: bool) -> None:
    """ Prints statistics about crawled data.

    Args:
          crawl_data: The data to process.
          plot_teu_hist: If true, plots TEU histogram in file teu_hist.eps.
          export_ports: If true, exports port list in file port.txt.
    """
    ports: Set[str] = set()
    vessel_id: str; schedule: List[ScheduleEntry]
    for vessel_id, schedule in crawl_data.schedules_data.items():
        entry: ScheduleEntry
        for entry in schedule:
            ports.add(entry.port)
    item: str
    ports: List[str] = sorted([item for item in ports if item != ''])
    logging.info("There are " + str(len(ports)) + " ports inside.")
    logging.info("Ports: " + " ".join(ports))

    array_teu: List[int] = list()
    vessel_id: str; info_dict: Dict[str, Any]
    for vessel_id, info_dict in crawl_data.dict_vessel_data.items():
        name: str; value: Any
        for name, value in info_dict.items():
            if name.find("TEU") != -1 and value is not None:
                array_teu.append(int(value))
    array_teu.sort()

    capacity: int
    logging.info("TEU values: " + " ".join([str(capacity) for capacity in array_teu]))

    if plot_teu_hist:
        plt.hist(array_teu, 30)
        plt.savefig("teu_hist.eps")
        plt.clf()

    if export_ports:
        with open("port.txt", "w") as port_file:
            port_name: str
            for port_name in ports:
                print(port_name, file=port_file)
