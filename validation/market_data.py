""" Implements API for generating MarketData, which states for a single evaluation trajectory.
The entity is described in the structure called MarketData, and the function generating MarketData
from InputData is called create_market_data. The functions write_market_data and read_market_data
implement the input-output procedures.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Dict
from typing import Union
from typing import TextIO
from typing import List
from typing import Any

import numpy

from generation.input_data import InputData
from demand import AbstractDemand
from demand import LinearDemand
from demand import ExponentialDemand


class MarketData:
    """ MarketData describes a particular realization trajectory. This information is supposed
    to be used during evaluation.

    Attributes:
        id_event_to_wpay: Structure with sampled willingness to pay. The following indexation is assumed:
            [id_event(pricing)][id_itinerary] -> array of buyers with willingness to pay.
        allotment_show_count: Structure with information about show counts for allotments. The indexation is:
            [id_allotment][id_itinerary] -> shown amount for itinerary.
        spot_show_tuples: Structure with information about show behavior for spot market. The indexation is:
            [id_itinerary] -> array_of_tuples (pricing_event_id, index_in_sample, willingness_to_pay, 0|1).
    """
    def __init__(self) -> None:
        self.id_event_to_wpay: Dict[int, Dict[int, Union[numpy.array, List[float]]]] = dict()
        self.allotment_show_count: List[Dict[int, int]] = list()
        self.spot_show_tuples: List[List[List[Any]]] = list()


def create_market_data(input_data: InputData, make_cleaning: bool = False) -> MarketData:
    """ Creates an instance of Market Data.

    Args:
        input_data: The InputData structure with static information.
        make_cleaning: Whether to clean memory. May help for big datasets and small RAM.

    Returns:
        The newly created instance of MarketData.
    """
    market_data: MarketData = MarketData()
    market_data.spot_show_tuples = [list() for _ in input_data.array_itineraries]
    market_data.allotment_show_count = [dict() for _ in input_data.array_allotments]

    allotment: InputData.Allotment
    for allotment in input_data.array_allotments:
        count_dict: Dict[int, int] = dict()
        entry: InputData.AllotmentEntry
        for entry in allotment.entries:
            itinerary_id: int = entry.itinerary.id_
            shown_count: int = entry.show_rv.generate()
            count_dict[itinerary_id] = shown_count
        market_data.allotment_show_count[allotment.id_] = count_dict

    if make_cleaning:
        if hasattr(input_data, 'array_arcs'):
            del input_data.array_arcs
        if hasattr(input_data, 'array_allotment_entries'):
            del input_data.array_allotment_entries
        if hasattr(input_data, 'array_nodes'):
            del input_data.array_nodes
        if hasattr(input_data, 'array_ports'):
            del input_data.array_ports
        if hasattr(input_data, 'array_vessels'):
            del input_data.array_vessels

    event_index: int; event: InputData.Event
    for event_index, event in enumerate(input_data.array_events):
        if event.type_ is InputData.EventType.pricing:
            market_data.id_event_to_wpay[event.relative_time] = dict()
            id_itinerary: int; demand: Union[LinearDemand, ExponentialDemand, AbstractDemand]
            for id_itinerary, demand in zip(event.related_itinerary_ids, event.demands):
                if type(demand) is LinearDemand:
                    sample_size: int = int(demand.additive)
                    uniform_right: float = - demand.additive / demand.multiplicative
                    uniform_left: float = 0
                    sample: numpy.array = numpy.random.uniform(uniform_left, uniform_right, sample_size)
                elif type(demand) is ExponentialDemand:
                    sample_size: int = int(demand.scale + 1)
                    mean: float = 1. / demand.sensitivity
                    sample: numpy.array = numpy.random.exponential(mean, sample_size)
                else:
                    raise ValueError("Demand is of unrecognized type.")
                index: int; value: float
                for index, value in enumerate(sample):
                    market_data.spot_show_tuples[id_itinerary].append([event.relative_time, index, value, 2])
                market_data.id_event_to_wpay[event.relative_time][id_itinerary] = sample
        elif event.type_ is InputData.EventType.cutoff:
            id_itinerary: int
            for id_itinerary in event.related_itinerary_ids:
                itinerary: InputData.Itinerary = input_data.array_itineraries[id_itinerary]
                show_rate_proba: float = itinerary.show_rv_func.estimated_proba
                realizations: numpy.array = numpy.random.binomial(
                    1, show_rate_proba, len(market_data.spot_show_tuples[id_itinerary]))
                index: int; tuple_entry: List[Any]
                for index, tuple_entry in enumerate(market_data.spot_show_tuples[id_itinerary]):
                    tuple_entry[3] = realizations[index]
                market_data.spot_show_tuples[id_itinerary].sort(key=lambda x: x[1])

    return market_data


def write_market_data(market_data: MarketData, file_address: str) -> None:
    """ Writes MarketData to file.

    Args:
        market_data: The instance of MarketData to export.
        file_address: The address of export file.
    """
    output: TextIO
    with open(file_address, "w") as output:
        print("MarketData:", file=output)
        print("id_event_to_wpay", file=output)
        print(len(market_data.id_event_to_wpay), file=output)
        id_event: int; sample_dict: Dict[str, Any]
        for id_event, sample_dict in sorted(market_data.id_event_to_wpay.items()):
            print(len(sample_dict), file=output)
            id_itinerary: int; sample: Union[List[float], numpy.array]
            for id_itinerary, sample in sorted(sample_dict.items()):
                print(id_event, id_itinerary, len(sample), sep=' ', file=output)
                entry: float
                for entry in sample:
                    print(entry, sep=' ', end=' ', file=output)
                print("", file=output)

        print("allotment_show_count", file=output)
        print(len(market_data.allotment_show_count), file=output)
        id_allotment: int; count_dict: Dict[int, int]
        for id_allotment, count_dict in enumerate(market_data.allotment_show_count):
            print(id_allotment, len(count_dict), file=output)
            id_itinerary: int; show_count: int
            for id_itinerary, show_count in sorted(count_dict.items()):
                print(id_allotment, id_itinerary, show_count, sep=' ', file=output)

        print("spot_show_tuples", file=output)
        print(len(market_data.spot_show_tuples), file=output)
        id_itinerary: int; show_entry: List[Any]
        for id_itinerary, show_entry in enumerate(market_data.spot_show_tuples):
            print(id_itinerary, len(show_entry), file=output)
            realization: Any
            for realization in show_entry:
                print(id_itinerary, realization[0], realization[1], realization[2], realization[3], file=output)


def read_market_data(file_address: str) -> MarketData:
    """ Reads MarketData from file.
    
    Args:
        file_address: The address of file to read MarketData from.

    Returns:
        The freshly read instance of MarketData.
    """
    market_data: MarketData = MarketData()
    with open(file_address, "r") as input_file:
        input_file.readline()
        input_file.readline()
        pricing_event_count: int = int(input_file.readline().strip().split()[0])
        index_pricing_event: int
        for index_pricing_event in range(pricing_event_count):
            related_itinerary_count: int = int(input_file.readline().strip().split()[0])
            index_itinerary: int
            for index_itinerary in range(related_itinerary_count):
                line: List[str] = input_file.readline().strip().split()
                relative_time: int = int(line[0])
                if relative_time not in market_data.id_event_to_wpay:
                    market_data.id_event_to_wpay[relative_time] = dict()
                event_dict: Dict[int, List[float]]
                event_dict = market_data.id_event_to_wpay[relative_time]
                itinerary_id: int = int(line[1])
                sample_len: int = int(line[2])
                sample: List[float] = list()
                line: List[str] = input_file.readline().strip().split()
                index_sample: int
                for index_sample in range(0, sample_len):
                    sample.append(float(line[index_sample]))
                event_dict[itinerary_id] = sample
        input_file.readline()
        allotment_count: int = int(input_file.readline().strip().split()[0])
        market_data.allotment_show_count = [dict() for _ in range(allotment_count)]
        idx_: int
        for idx_ in range(allotment_count):
            dict_len: int = int(input_file.readline().strip().split()[1])
            index: int
            for index in range(dict_len):
                info_line: List[str] = input_file.readline().strip().split()
                id_allotment: int = int(info_line[0])
                id_itinerary: int = int(info_line[1])
                show_count: int = int(info_line[2])
                market_data.allotment_show_count[id_allotment][id_itinerary] = show_count

        input_file.readline()
        itinerary_count: int = int(input_file.readline().strip().split()[0])
        market_data.spot_show_tuples = [list() for _ in range(itinerary_count)]

        idx_: int
        for idx_ in range(itinerary_count):
            list_len: int = int(input_file.readline().strip().split()[1])
            index: int
            for index in range(list_len):
                info_line: List[str] = input_file.readline().strip().split()
                id_itinerary: int = int(info_line[0])
                relative_time: int = int(info_line[1])
                index_in_sample: int = int(info_line[2])
                willingness_to_pay: float = float(info_line[3])
                show_flag: int = int(info_line[4])
                market_data.spot_show_tuples[id_itinerary].append(
                    [relative_time, index_in_sample, willingness_to_pay, show_flag])
        id_itinerary: int
        for id_itinerary in range(itinerary_count):
            market_data.spot_show_tuples[id_itinerary].sort(key=lambda x: x[1])
    return market_data

