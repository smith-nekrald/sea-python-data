""" Implements the input-output functionality for InputData.
The two main methods are: write_input_data and  read_input_data.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import List
from typing import Any
from typing import TextIO
from typing import Callable
from typing import Optional
from typing import Literal
from typing import Type

from generation.input_data import InputData
from show_rate import ShowRate
from demand import DemandType
from demand import demand_factory_method


def _print_array_to_file(name: str, array: List[Any], output_file: TextIO) -> None:
    """ Prints array to file member-by-member.

    Args:
        name: The name description of the array to print.
        array:  The array to print.
        output_file: The file to write the result.
    """
    print(name, len(array), file=output_file)
    member: Any
    for member in array:
        print(member, file=output_file)


def write_input_data(input_data: InputData, file_address: str) -> None:
    """ Writes input data to a file.

    Args:
        input_data: The InputData object to export.
        file_address: The address of the file to export InputData.
    """
    output_file: TextIO
    with open(file_address, "w") as output_file:
        print("InputData:", file=output_file)
        _print_array_to_file("Ports:", input_data.array_ports, output_file)
        _print_array_to_file("Nodes:", input_data.array_nodes, output_file)
        _print_array_to_file("Vessels:", input_data.array_vessels, output_file)
        _print_array_to_file("Arcs:", input_data.array_arcs, output_file)
        _print_array_to_file("Itineraries:", input_data.array_itineraries, output_file)
        _print_array_to_file("AllotmentEntries:", input_data.array_allotment_entries, output_file)
        _print_array_to_file("Allotments:", input_data.array_allotments, output_file)
        _print_array_to_file("Events:", input_data.array_events, output_file)
        print("SelectOneGroups:", len(input_data.select_one_groups), file=output_file)
        group: List[int]
        for group in input_data.select_one_groups:
            member: int
            for member in group:
                print(member, end=' ', file=output_file)
            print("", file=output_file)
        print("LeaseCost:", input_data.lease_cost, file=output_file)


def _convert_or_none(field: Any, converter: Callable[[Any], Any]) -> Optional[Any]:
    """ Converter method. Converts field into a format using converter. In case
    conversion results in error, returns None.

    Args:
        field: Entity to convert. Usually string.
        converter: Callable that converts. Usually basic class type, e.g. float, int, etc.

    Returns:
        The result of conversion if successful, None otherwise.
    """
    res: Optional[Any]
    try:
        res = converter(field)
    except ValueError:
        res = None
    return res


def read_ports(input_data: InputData, input_file: TextIO) -> None:
    """ Reads ports to InputData from file.

    Args:
        input_data: The InputData entity to fill with ports.
        input_file:  The file to read ports from.
    """
    port_header: List[str] = input_file.readline().strip().split()
    assert(port_header[0] == "Ports:")
    port_count: int = int(port_header[1])
    idx: int
    for idx in range(port_count):
        line_port: List[str] = input_file.readline().strip().split()
        port: InputData.Port = InputData.Port()
        port.id_ = _convert_or_none(line_port[3], int)
        port.hiring_cost = _convert_or_none(line_port[6], float)
        port.off_hiring_cost = _convert_or_none(line_port[9], float)
        port.load_cost = _convert_or_none(line_port[12], float)
        port.off_load_cost = _convert_or_none(line_port[15], float)
        port.storage_cost = _convert_or_none(line_port[18], float)
        port.initial_container_count = _convert_or_none(line_port[21], int)
        port.geography = _convert_or_none(line_port[24], int)
        port.final_container_count = _convert_or_none(line_port[27], int)
        input_data.array_ports.append(port)
    input_data.array_ports.sort(key=lambda member_port: member_port.id_)


def read_nodes(input_data: InputData, input_file: TextIO) -> None:
    """ Reads nodes to InputData from file.

    Args:
        input_data: The InputData entity to fill with nodes.
        input_file: The file to read nodes from.
    """
    node_header: List[str] = input_file.readline().strip().split()
    assert(node_header[0] == "Nodes:")
    node_count: int = int(node_header[1])
    idx: int
    for idx in range(node_count):
        node_line: List[str] = input_file.readline().strip().split()
        id_: Optional[int] = _convert_or_none(node_line[3], int)
        port_id: Optional[int] = _convert_or_none(node_line[6], int)
        real_time: Optional[float] = _convert_or_none(node_line[9], float)
        type_: Optional[Literal[InputData.NodeType.arrival, InputData.NodeType.departure]] = None
        if node_line[12] == "NodeType.arrival":
            type_ = InputData.NodeType.arrival
        elif node_line[12] == "NodeType.departure":
            type_ = InputData.NodeType.departure
        node: InputData.Node = InputData.Node(port_id, real_time, type_, id_)
        input_data.array_nodes.append(node)
    input_data.array_nodes.sort(key=lambda member_node: member_node.id_)


def read_vessels(input_data: InputData, input_file: TextIO) -> None:
    """ Reads vessels for InputData from file.

    Args:
        input_data: The InputData object to fill with read vessels.
        input_file: The file to read vessels from.
    """
    vessel_header: List[str] = input_file.readline().strip().split()
    assert(vessel_header[0] == "Vessels:")
    vessel_count: int = int(vessel_header[1])
    idx: int
    for idx in range(vessel_count):
        vessel_line: List[str] = input_file.readline().strip().split()
        vessel: InputData.VesselData = InputData.VesselData()
        vessel.id_ = _convert_or_none(vessel_line[3], int)
        vessel.capacity = _convert_or_none(vessel_line[6], int)
        vessel.speed_avg = _convert_or_none(vessel_line[9], float)
        vessel.way = list()
        way_len: int = _convert_or_none(vessel_line[12], int)
        way_line: List[str] = input_file.readline().strip().split()
        index: int
        for index in range(way_len):
            vessel.way.append(_convert_or_none(way_line[index + 2], int))
        input_data.array_vessels.append(vessel)
    input_data.array_vessels.sort(key=lambda member_vessel: member_vessel.id_)


def read_arcs(input_data: InputData, input_file: TextIO) -> None:
    """ Reads arcs for InputData from file.

    Args:
        input_data: The InputData entity to fill with arcs.
        input_file: The file to read arcs from.
    """
    arc_header: List[str] = input_file.readline().strip().split()
    assert(arc_header[0] == "Arcs:")
    arc_count: int = int(arc_header[1])
    idx: int
    for idx in range(arc_count):
        arc_line: List[str] = input_file.readline().strip().split()
        id_: Optional[int] = _convert_or_none(arc_line[3], int)
        from_node_id: Optional[int] = _convert_or_none(arc_line[6], int)
        from_node: InputData.Node = input_data.array_nodes[from_node_id]
        to_node_id: Optional[int] = _convert_or_none(arc_line[9], int)
        to_node: InputData.Node = input_data.array_nodes[to_node_id]
        ArcType: Type[InputData.ArcType] = InputData.ArcType
        type_: Optional[Literal[ArcType.wait, ArcType.travel, ArcType.reload]] = None
        if arc_line[12] == "ArcType.travel":
            type_ = InputData.ArcType.travel
        elif arc_line[12] == "ArcType.reload":
            type_ = InputData.ArcType.reload
        elif arc_line[12] == "ArcType.wait":
            type_ = InputData.ArcType.wait
        vessel_id: Optional[int] = _convert_or_none(arc_line[15], int)
        cost: Optional[float] = _convert_or_none(arc_line[18], float)
        empty_cost: Optional[float] = _convert_or_none(arc_line[21], float)
        arc: InputData.Arc = InputData.Arc(from_node, to_node, type_, vessel_id, id_, cost, empty_cost)
        input_data.array_arcs.append(arc)
    input_data.array_arcs.sort(key=lambda member_arc: member_arc.id_)


def read_itineraries(input_data: InputData, input_file: TextIO) -> None:
    """ Reads itineraries for InputData from file.

    Args:
        input_data: The InputData entity to fill with itineraries.
        input_file: The file to read itineraries from.
    """
    itineraries_header: List[str] = input_file.readline().strip().split()
    assert(itineraries_header[0] == "Itineraries:")
    itinerary_count: Optional[int] = int(itineraries_header[1])
    idx: int
    for idx in range(itinerary_count):
        itinerary_line: List[str] = input_file.readline().strip().split()
        itinerary: InputData.Itinerary = InputData.Itinerary()
        itinerary.id_ = _convert_or_none(itinerary_line[3], int)
        itinerary.return_price = _convert_or_none(itinerary_line[6], float)
        itinerary.prepared_capacity = _convert_or_none(itinerary_line[9], float)
        itinerary.cost = _convert_or_none(itinerary_line[12], float)
        itinerary.empty_cost = _convert_or_none(itinerary_line[15], float)
        itinerary.decline_cost = _convert_or_none(itinerary_line[18], float)
        itinerary.ordered_arcs = list()
        arc_count: Optional[int] = _convert_or_none(itinerary_line[21], int)
        line_ordered_arcs: List[str] = input_file.readline().strip().split()
        index: int
        for index in range(arc_count):
            arc_id: int = int(line_ordered_arcs[2 + index])
            itinerary.ordered_arcs.append(input_data.array_arcs[arc_id])
        line_show_rate: List[str] = input_file.readline().strip().split()
        assert(line_show_rate[2] == "ShowRate:")
        if line_show_rate[5] == "binomial":
            proba: Optional[float] = _convert_or_none(line_show_rate[8], float)
            itinerary.show_rv_func = ShowRate(proba)
        else:
            raise ValueError("Strange spot show rate!")
        input_data.array_itineraries.append(itinerary)
    input_data.array_itineraries.sort(key=lambda member_it: member_it.id_)


def read_allotment_entries(input_data: InputData, input_file: TextIO) -> None:
    """ Reads allotment entries for InputData from file.

    Args:
        input_data: The InputData to fill with allotment entries.
        input_file:  The file to read allotment entries from.
    """
    entries_header: List[str] = input_file.readline().strip().split()
    assert(entries_header[0] == "AllotmentEntries:")
    entry_count: int = int(entries_header[1])
    idx: int
    for idx in range(entry_count):
        entry_line: List[str] = input_file.readline().strip().split()
        entry: InputData.AllotmentEntry = InputData.AllotmentEntry()
        assert(entry_line[0] == "AllotmentEntry:")
        entry.id_ = _convert_or_none(entry_line[3], int)
        itinerary_id = _convert_or_none(entry_line[6], int)
        entry.itinerary = input_data.array_itineraries[itinerary_id]
        entry.product_amount = _convert_or_none(entry_line[9], int)
        entry.cancellation_price = _convert_or_none(entry_line[12], float)
        entry.price = _convert_or_none(entry_line[15], float)
        show_rv_line: List[str] = input_file.readline().strip().split()
        assert(show_rv_line[2] == "RandomVariable:")
        if show_rv_line[5] == "binomial":
            throw_count: int = _convert_or_none(show_rv_line[8], int)
            proba: float = _convert_or_none(show_rv_line[11], float)
            show_rate: ShowRate = ShowRate(proba)
            entry.show_rv = show_rate.get_show_rv(throw_count)
        else:
            raise ValueError("Strange allotment show rate!")
        input_data.array_allotment_entries.append(entry)
    input_data.array_allotment_entries.sort(key=lambda member_entry: member_entry.id_)


def read_allotments(input_data: InputData, input_file: TextIO) -> None:
    """ Reads allotments for InputData from file.

    Args:
        input_data: The InputData entity to fill with allotments.
        input_file: The file to read allotments from.
    """
    allotment_header: List[str] = input_file.readline().strip().split()
    assert(allotment_header[0] == "Allotments:")
    allotment_count: int = int(allotment_header[1])
    idx: int
    for idx in range(allotment_count):
        line_allotment: List[str] = input_file.readline().strip().split()
        allotment: InputData.Allotment = InputData.Allotment()
        allotment.id_ = _convert_or_none(line_allotment[3], int)
        entry_count: int = _convert_or_none(line_allotment[6], int)
        entry_line: List[str] = input_file.readline().strip().split()
        index: int
        for index in range(entry_count):
            entry_id: int = _convert_or_none(entry_line[index + 2], int)
            allotment.entries.append(input_data.array_allotment_entries[entry_id])
        input_data.array_allotments.append(allotment)
    input_data.array_allotments.sort(key=lambda member_allotment: member_allotment.id_)


def read_events(input_data: InputData, input_file: TextIO) -> None:
    """ Reads events for InputData from file.

    Args:
        input_data: The InputData entity to fill with events.
        input_file: The file to read events from.
    """
    input_data.array_events = list()
    event_header: List[str] = input_file.readline().strip().split()
    assert(event_header[0] == "Events:")
    event_count: int = int(event_header[1])
    idx: int
    for idx in range(event_count):
        line_event: List[str] = input_file.readline().strip().split()
        str_event_type: str = line_event[3]
        EventType: Type[InputData.EventType] = InputData.EventType
        event_type: Optional[Literal[EventType.arrival, EventType.cutoff, EventType.pricing]] = None
        if str_event_type == "EventType.arrival":
            event_type = InputData.EventType.arrival
        elif str_event_type == "EventType.cutoff":
            event_type = InputData.EventType.cutoff
        elif str_event_type == "EventType.pricing":
            event_type = InputData.EventType.pricing
        real_time: float = _convert_or_none(line_event[6], float)
        event: InputData.Event = InputData.Event(event_type, real_time)
        event.relative_time = _convert_or_none(line_event[9], int)
        event.duration = _convert_or_none(line_event[12], float)
        based_node_id: int = _convert_or_none(line_event[15], int)
        based_arc_id: int = _convert_or_none(line_event[18], int)
        if based_node_id is not None:
            event.based_node = input_data.array_nodes[based_node_id]
        if based_arc_id is not None:
            event.based_arc = input_data.array_arcs[based_arc_id]
        related_itinerary_count: int = _convert_or_none(line_event[21], int)
        demands_count: int = _convert_or_none(line_event[24], int)
        line_related_itineraries: List[str] = input_file.readline().strip().split()
        index: int
        for index in range(related_itinerary_count):
            event.related_itinerary_ids.append(int(line_related_itineraries[index + 2]))
        if event.type_ == InputData.EventType.pricing:
            index: int
            for index in range(demands_count):
                demand_line: List[str] = input_file.readline().strip().split()
                demand_type_str: str = demand_line[8]
                param_0: float = _convert_or_none(demand_line[11], float)
                param_1: float = _convert_or_none(demand_line[14], float)
                demand_type: Literal[DemandType.linear, DemandType.exponential]
                if demand_type_str == "DemandType.linear":
                    demand_type = DemandType.linear
                    param_0, param_1 = param_1, param_0
                elif demand_type_str == "DemandType.exponential":
                    demand_type = DemandType.exponential
                else:
                    raise ValueError("Unknown demand type!")
                event.demands.append(demand_factory_method(demand_type, param_0, param_1))
        empty_line: str = input_file.readline()
        input_data.array_events.append(event)
    input_data.array_events.sort(key=lambda member_event: member_event.relative_time)


def read_groups(input_data: InputData, input_file: TextIO) -> None:
    """ Reads select_one_groups (groups of allotments, only one allotment
    in each group is selected) for InputData.

    Args:
        input_data: The InputData to fill.
        input_file: File to read the InputData from.
    """
    group_header: List[str] = input_file.readline().strip().split()
    assert(group_header[0] == "SelectOneGroups:")
    group_count: int = int(group_header[1])
    idx: int
    for idx in range(group_count):
        group_line: List[str] = input_file.readline().strip().split()
        group: List[int] = list()
        allotment_index: str
        for allotment_index in group_line:
            group.append(int(allotment_index))
        input_data.select_one_groups.append(group)


def read_input_data(file_address: str) -> InputData:
    """ Reads InputData from file.

    Args:
        file_address: The address of the file with InputData.

    Returns:
         The read InputData.
    """
    input_data: InputData = InputData()
    input_file: TextIO
    with open(file_address, "r") as input_file:
        header: str = input_file.readline().strip()
        assert(header == "InputData:")
        read_ports(input_data, input_file)
        read_nodes(input_data, input_file)
        read_vessels(input_data, input_file)
        read_arcs(input_data, input_file)
        read_itineraries(input_data, input_file)
        read_allotment_entries(input_data, input_file)
        read_allotments(input_data, input_file)
        read_events(input_data, input_file)
        read_groups(input_data, input_file)
        lease_cost_line: List[str] = input_file.readline().split()
        input_data.lease_cost = float(lease_cost_line[1])
    return input_data
