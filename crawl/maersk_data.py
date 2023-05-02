""" Introduces classes for data storage.
Also provides methods for pickling and unpickling data.
"""
from __future__ import annotations

from typing import Dict
from typing import Any
from typing import List

import logging
import pickle
import os
import matplotlib.pyplot as plt

from datetime import datetime


def _make_date_from_string(date_string: str):
    """ Converts string to datetime object."""
    date_object = datetime.strptime(date_string, '%d %b %Y, %H:%M')
    return date_object


class ScheduleEntry:
    """ Describes each entry in schedule."""

    def __init__(self, info_entry):
        """ Direct initialization from info_entry
        obtained via Beautiful Soup.
        """
        self.port: str = str(info_entry[0]).strip()
        self.terminal: str = str(info_entry[1]).strip()
        self.arrival: datetime = _make_date_from_string(str(info_entry[2]).strip())
        self.voyage: str = str(info_entry[3]).strip()
        self.departure: datetime = _make_date_from_string(str(info_entry[4]).strip())

    def __eq__(self, other: ScheduleEntry) -> bool:
        return (self.port == other.port and self.terminal == other.terminal and
                self.arrival == other.arrival and self.departure == other.departure and
                self.voyage == other.voyage)

    def __ne__(self, other: ScheduleEntry):
        return not self.__eq__(other)

    def __str__(self):
        return ("port: " + self.port + ", terminal: " + self.terminal +
                ", voyage: " + self.voyage + ", arrival " + str(self.arrival) +
                ", departure: " + str(self.departure) + ".")

    def __repr__(self):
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


def export_crawled(crawl_data: CrawlData, file_name: str):
    """ Pickles crawl_data to file with address file_name."""
    if os.path.exists(file_name):
        os.remove(file_name)
    export_file = open(file_name, "wb")
    pickle.dump(crawl_data, export_file, -1)


def import_crawled(file_path: str) -> CrawlData:
    """ Imports previously pickled CrawlData from file.
    Returns loaded object. """
    import_file = open(file_path, "rb")
    crawl_data = pickle.load(import_file)
    return crawl_data


def filter_data(crawl_data: CrawlData):
    """ Removes empty ports from data."""

    for vessel_id, schedule in crawl_data.schedules_data.items():
        crawl_data.schedules_data[vessel_id] = [entry for entry in schedule if entry.port != '']

    for vessel_id, vessel_dict in crawl_data.dict_vessel_data.items():
        for name, value in vessel_dict.items():
            if type(value) is str:
                if name.find("TEU") != -1:
                    value = value.strip()
                    if value != '':
                        vessel_dict[name] = int(value)
                    else:
                        vessel_dict[name] = None


def crawled_data_analysis(crawl_data: CrawlData, plot_teu_hist: bool, export_ports: bool):
    """ Prints statistics about crawled data."""
    ports = set()
    for vessel_id, schedule in crawl_data.schedules_data.items():
        for entry in schedule:
            ports.add(entry.port)
    ports = sorted([item for item in ports if item != ''])
    logging.info("There are " + str(len(ports)) + " ports inside.")
    logging.info("Ports: " + " ".join(ports))

    array_teu = list()
    for vessel_id, info_dict in crawl_data.dict_vessel_data.items():
        for name, value in info_dict.items():
            if name.find("TEU") != -1 and value is not None:
                array_teu.append(value)
    array_teu.sort()
    logging.info("TEU values: " + " ".join([str(item) for item in array_teu]))

    if plot_teu_hist:
        plt.hist(array_teu, 30)
        plt.savefig("teu_hist.png")
        plt.clf()

    if export_ports:
        with open("port.txt", "w") as port_file:
            for port_name in ports:
                print(port_name, file=port_file)
