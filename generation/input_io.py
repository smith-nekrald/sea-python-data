from generation.input_data import InputData
from show_rate import ShowRate
from demand import DemandType
from demand import demand_factory_method

# IO-related functions.


def _print_array_to_file(name, array, output_file):
    print(name, len(array), file=output_file)
    for member in array:
        print(member, file=output_file)


def write_input_data(input_data: InputData, file_address: str):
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
        for group in input_data.select_one_groups:
            for member in group:
                print(member, end=' ', file=output_file)
            print("", file=output_file)
        print("LeaseCost:", input_data.lease_cost, file=output_file)


def _convert_or_none(field, converter):
    try:
        res = converter(field)
    except ValueError:
        res = None
    return res


def read_ports(input_data: InputData, input_file):
    port_header = input_file.readline().strip().split()
    assert(port_header[0] == "Ports:")
    port_count = int(port_header[1])
    for _ in range(port_count):
        line_port = input_file.readline().strip().split()
        port = InputData.Port()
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


def read_nodes(input_data: InputData, input_file):
    node_header = input_file.readline().strip().split()
    assert(node_header[0] == "Nodes:")
    node_count = int(node_header[1])
    for _ in range(node_count):
        node_line = input_file.readline().strip().split()
        id_ = _convert_or_none(node_line[3], int)
        port_id = _convert_or_none(node_line[6], int)
        real_time = _convert_or_none(node_line[9], float)
        type_ = None
        if node_line[12] == "NodeType.arrival":
            type_ = InputData.NodeType.arrival
        elif node_line[12] == "NodeType.departure":
            type_ = InputData.NodeType.departure
        node = InputData.Node(port_id, real_time, type_, id_)
        input_data.array_nodes.append(node)
    input_data.array_nodes.sort(key=lambda member_node: member_node.id_)


def read_vessels(input_data: InputData, input_file):
    vessel_header = input_file.readline().strip().split()
    assert(vessel_header[0] == "Vessels:")
    vessel_count = int(vessel_header[1])
    for _ in range(vessel_count):
        vessel_line = input_file.readline().strip().split()
        vessel = InputData.VesselData()
        vessel.id_ = _convert_or_none(vessel_line[3], int)
        vessel.capacity = _convert_or_none(vessel_line[6], int)
        vessel.speed_avg = _convert_or_none(vessel_line[9], float)
        vessel.way = []
        way_len = _convert_or_none(vessel_line[12], int)
        way_line = input_file.readline().strip().split()
        for index in range(way_len):
            vessel.way.append(_convert_or_none(way_line[index + 2], int))
        input_data.array_vessels.append(vessel)
    input_data.array_vessels.sort(key=lambda member_vessel: member_vessel.id_)


def read_arcs(input_data:InputData, input_file):
    arc_header = input_file.readline().strip().split()
    assert(arc_header[0] == "Arcs:")
    arc_count = int(arc_header[1])
    for _ in range(arc_count):
        arc_line = input_file.readline().strip().split()
        id_ = _convert_or_none(arc_line[3], int)
        from_node_id = _convert_or_none(arc_line[6], int)
        from_node = input_data.array_nodes[from_node_id]
        to_node_id = _convert_or_none(arc_line[9], int)
        to_node = input_data.array_nodes[to_node_id]
        type_ = None
        if arc_line[12] == "ArcType.travel":
            type_ = InputData.ArcType.travel
        elif arc_line[12] == "ArcType.reload":
            type_ = InputData.ArcType.reload
        elif arc_line[12] == "ArcType.wait":
            type_ = InputData.ArcType.wait
        vessel_id = _convert_or_none(arc_line[15], int)
        cost = _convert_or_none(arc_line[18], float)
        empty_cost = _convert_or_none(arc_line[21], float)
        arc = InputData.Arc(from_node, to_node, type_,
                            vessel_id, id_, cost, empty_cost)
        input_data.array_arcs.append(arc)
    input_data.array_arcs.sort(key=lambda member_arc: member_arc.id_)


def read_itineraries(input_data: InputData, input_file):
    itineraries_header = input_file.readline().strip().split()
    assert(itineraries_header[0] == "Itineraries:")
    itinerary_count = int(itineraries_header[1])
    for _ in range(itinerary_count):
        itinerary_line = input_file.readline().strip().split()
        itinerary = InputData.Itinerary()
        itinerary.id_ = _convert_or_none(itinerary_line[3], int)
        itinerary.return_price = _convert_or_none(itinerary_line[6], float)
        itinerary.prepared_capacity = _convert_or_none(itinerary_line[9], float)
        itinerary.cost = _convert_or_none(itinerary_line[12], float)
        itinerary.empty_cost = _convert_or_none(itinerary_line[15], float)
        itinerary.decline_cost = _convert_or_none(itinerary_line[18], float)
        itinerary.ordered_arcs = []
        arc_count = _convert_or_none(itinerary_line[21], int)
        line_ordered_arcs = input_file.readline().strip().split()
        for index in range(arc_count):
            arc_id = int(line_ordered_arcs[2 + index])
            itinerary.ordered_arcs.append(input_data.array_arcs[arc_id])
        line_show_rate = input_file.readline().strip().split()
        assert(line_show_rate[2] == "ShowRate:")
        if line_show_rate[5] == "binomial":
            proba = _convert_or_none(line_show_rate[8], float)
            itinerary.show_rv_func = ShowRate(proba)
        else:
            raise ValueError("Strange spot show rate!")
        input_data.array_itineraries.append(itinerary)
    input_data.array_itineraries.sort(key=lambda member_it: member_it.id_)


def read_allotment_entries(input_data, input_file):
    entries_header = input_file.readline().strip().split()
    assert(entries_header[0] == "AllotmentEntries:")
    entry_count = int(entries_header[1])
    for _ in range(entry_count):
        entry_line = input_file.readline().strip().split()
        entry = InputData.AllotmentEntry()
        assert(entry_line[0] == "AllotmentEntry:")
        entry.id_ = _convert_or_none(entry_line[3], int)
        itinerary_id  = _convert_or_none(entry_line[6], int)
        entry.itinerary = input_data.array_itineraries[itinerary_id]
        entry.product_amount = _convert_or_none(entry_line[9], int)
        entry.cancellation_price = _convert_or_none(entry_line[12], float)
        entry.price = _convert_or_none(entry_line[15], float)
        show_rv_line = input_file.readline().strip().split()
        assert(show_rv_line[2] == "RandomVariable:")
        if show_rv_line[5] == "binomial":
            throw_count = _convert_or_none(show_rv_line[8], int)
            proba = _convert_or_none(show_rv_line[11], float)
            show_rate = ShowRate(proba)
            entry.show_rv = show_rate.get_show_rv(throw_count)
        else:
            raise ValueError("Strange allotment show rate!")
        input_data.array_allotment_entries.append(entry)
    input_data.array_allotment_entries.sort(key=lambda member_entry: member_entry.id_)


def read_allotments(input_data, input_file):
    allotment_header = input_file.readline().strip().split()
    assert(allotment_header[0] == "Allotments:")
    allotment_count = int(allotment_header[1])
    for _ in range(allotment_count):
        line_allotment = input_file.readline().strip().split()
        allotment = InputData.Allotment()
        allotment.id_ = _convert_or_none(line_allotment[3], int)
        entry_count = _convert_or_none(line_allotment[6], int)
        entry_line = input_file.readline().strip().split()
        for index in range(entry_count):
            entry_id = _convert_or_none(entry_line[index + 2], int)
            allotment.entries.append(input_data.array_allotment_entries[entry_id])
        input_data.array_allotments.append(allotment)
    input_data.array_allotments.sort(key=lambda member_allotment: member_allotment.id_)


def read_events(input_data, input_file):
    input_data.array_events = []
    event_header = input_file.readline().strip().split()
    assert(event_header[0] == "Events:")
    event_count = int(event_header[1])
    for _ in range(event_count):
        line_event = input_file.readline().strip().split()
        str_event_type = line_event[3]
        event_type = None
        if str_event_type == "EventType.arrival":
            event_type = InputData.EventType.arrival
        elif str_event_type == "EventType.cutoff":
            event_type = InputData.EventType.cutoff
        elif str_event_type == "EventType.pricing":
            event_type = InputData.EventType.pricing
        real_time = _convert_or_none(line_event[6], float)
        event = InputData.Event(event_type, real_time)
        event.relative_time = _convert_or_none(line_event[9], int)
        event.duration = _convert_or_none(line_event[12], float)
        based_node_id = _convert_or_none(line_event[15], int)
        based_arc_id = _convert_or_none(line_event[18], int)
        if based_node_id is not None:
            event.based_node = input_data.array_nodes[based_node_id]
        if based_arc_id is not None:
            event.based_arc = input_data.array_arcs[based_arc_id]
        related_itinerary_count = _convert_or_none(line_event[21], int)
        demands_count = _convert_or_none(line_event[24], int)
        line_related_itineraries = input_file.readline().strip().split()
        for index in range(related_itinerary_count):
            event.related_itinerary_ids.append(int(line_related_itineraries[index + 2]))
        if event.type_ == InputData.EventType.pricing:
            for index in range(demands_count):
                demand_line = input_file.readline().strip().split()
                demand_type_str = demand_line[8]
                param_0 = _convert_or_none(demand_line[11], float)
                param_1 = _convert_or_none(demand_line[14], float)
                if demand_type_str == "DemandType.linear":
                    demand_type = DemandType.linear
                elif demand_type_str == "DemandType.exponential":
                    demand_type = DemandType.exponential
                else:
                    raise ValueError("Unknown demand type!")
                event.demands.append(demand_factory_method(demand_type, param_0, param_1))
        empty_line = input_file.readline()
        input_data.array_events.append(event)
    input_data.array_events.sort(key=lambda member_event: member_event.relative_time)


def read_groups(input_data: InputData, input_file):
    group_header = input_file.readline().strip().split()
    assert(group_header[0] == "SelectOneGroups:")
    group_count = int(group_header[1])
    for _ in range(group_count):
        group_line = input_file.readline().strip().split()
        group = []
        for allotment_index in group_line:
            group.append(int(allotment_index))
        input_data.select_one_groups.append(group)


def read_input_data(file_address):
    input_data = InputData()
    with open(file_address, "r") as input_file:
        # Read header.
        header = input_file.readline().strip()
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
        lease_cost_line = input_file.readline().split()
        input_data.lease_cost = float(lease_cost_line[1])
    return input_data
