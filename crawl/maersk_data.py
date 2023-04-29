""" Introduces classes for data storage.
Also provides methods for pickling and unpickling data.
"""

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
        self.port = str(info_entry[0]).strip()
        self.terminal = str(info_entry[1]).strip()
        self.arrival = _make_date_from_string(str(info_entry[2]).strip())
        self.voyage = str(info_entry[3]).strip()
        self.departure = _make_date_from_string(str(info_entry[4]).strip())

    def __eq__(self, other):
        return (self.port == other.port and self.terminal == other.terminal and
                self.arrival == other.arrival and self.departure == other.departure and
                self.voyage == other.voyage)

    def __ne__(self, other):
        return not self.__eq__(other)

    def __str__(self):
        return ("port: " + self.port + ", terminal: " + self.terminal +
                ", voyage: " + self.voyage + ", arrival " + str(self.arrival) +
                ", departure: " + str(self.departure) + ".")

    def __repr__(self):
        return self.__str__()


class CrawlData:
    """ Contains data crawled from Maersk."""
    def __init__(self):
        """ Starting initialization suitable
        for further crawling.
        """
        self.vessel_info_done = False
        self.last_vessel_index = -1
        self.vessel_field_names = []
        self.array_vessel_data = []
        # Dictionary: vessel_id --> dictionary field -> info.
        self.dict_vessel_data = dict()
        # Dictionary: vessel_id -->  sequence of ScheduleEntry.
        self.schedules_data = dict()


def export_crawled(crawl_data: CrawlData, file_name: str = "pickle.dat"):
    """ Pickles crawl_data to file with address file_name."""
    if os.path.exists(file_name):
        os.remove(file_name)
    export_file = open(file_name, "wb")
    pickle.dump(crawl_data, export_file, -1)


def import_crawled(file_name: str = "pickle.dat") -> CrawlData:
    """ Imports previously pickled CrawlData from file.
    Returns loaded object. """
    import_file = open(file_name, "rb")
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


def crawled_data_analysis(crawl_data: CrawlData):
    """ Prints statistics about crawled data."""
    ports = set()
    for vessel_id, schedule in crawl_data.schedules_data.items():
        for entry in schedule:
            ports.add(entry.port)
    ports = sorted([item for item in ports if item != ''])
    print("There are " + str(len(ports)) + " ports inside.")
    print(ports)

    array_teu = []
    for vessel_id, info_dict in crawl_data.dict_vessel_data.items():
        for name, value in info_dict.items():
            if name.find("TEU") != -1 and value is not None:
                array_teu.append(value)
    array_teu.sort()
    print(array_teu)

    plt.hist(array_teu, 30)
    plt.savefig("teu_hist.png")
    plt.clf()

    with open("port.txt", "w") as port_file:
        for port_name in ports:
            print(port_name, file=port_file)
