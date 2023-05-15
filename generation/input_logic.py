import math
import logging
import numpy as np

from enum import Enum
from functools import cmp_to_key

from generation.input_data import InputData
from generation.config import GenerationConfig
from generation.random_container import RandomContainer
from show_rate import ShowRate
from demand import DemandType
from demand import demand_factory_method


# Naming for further easier class creation

EventType = InputData.EventType
NodeType = InputData.NodeType
ArcType = InputData.ArcType

Node = InputData.Node
Event = InputData.Event
Arc = InputData.Arc
Port = InputData.Port
VesselData = InputData.VesselData
VesselPath = InputData.VesselPath
Itinerary = InputData.Itinerary
Point2D = InputData.Point2D
AllotmentEntry = InputData.AllotmentEntry
Allotment = InputData.Allotment


# Functions registering different objects of InputData.

def _register_object_routine(input_data: InputData,
                             config: GenerationConfig,
                             random_container: RandomContainer,
                             array_for_add: list, object_to_add):
    """  General routine for registering object.
    Object is added to array, and id is assigned if it is None.
    If id is not note, checks that object by id in array and
    current object are the same object.
    """
    if object_to_add.id_ is None:
        object_to_add.id_ = len(array_for_add)
        array_for_add.append(object_to_add)
    else:
        assert (array_for_add[object_to_add.id_] is object_to_add)


def register_node(input_data: InputData,
                  config: GenerationConfig,
                  random_container: RandomContainer,
                  node: Node):
    """ Registers InputData.Node node to input_data.
    If node.id_ is None, id_ is assigned.
    Else consistency check is performed.
    """
    _register_object_routine(input_data, config, random_container,
                             input_data.array_nodes, node)


def register_port(input_data: InputData,
                  config: GenerationConfig,
                  random_container: RandomContainer,
                  port: Port):
    """ Registers InputData.Port port to input_data.
    If port.id_ is None, id_ is assigned.
    Else consistency check is performed.
    """
    _register_object_routine(input_data, config, random_container,
                             input_data.array_ports, port)


def register_vessel(input_data: InputData,
                    config: GenerationConfig,
                    random_container: RandomContainer,
                    vessel: VesselData):
    """ Registers InputData.VesselData vessel to input_data.
    If vessel.id_ is None, id_ is assigned.
    Else consistency check is performed.
    """
    _register_object_routine(input_data, config, random_container,
                             input_data.array_vessels, vessel)


def register_arc(input_data: InputData,
                 config: GenerationConfig,
                 random_container: RandomContainer,
                 arc: Arc):
    """ Registers InputData.Arc arc to input_data.
    Will assign required id to arc.
    Calls register_node if id is not assigned.
    """
    if arc.id_ is None:
        register_node(input_data, config, random_container, arc.from_node)
        register_node(input_data, config, random_container, arc.to_node)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_arcs, arc)


def register_path(input_data: InputData,
                  config: GenerationConfig,
                  random_container: RandomContainer,
                  path: VesselPath):
    """ Registers InputData.VesselPath path to input_data.
    Will assign id_ if needed.
    Calls register_arc if path.id_ is None (not assigned).
    """
    if path.id_ is None:
        for arc in path.arcs_in_path:
            register_arc(input_data, config, random_container, arc)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_vessel_paths, path)


def register_itinerary(input_data: InputData,
                       config: GenerationConfig,
                       random_container: RandomContainer,
                       itinerary: Itinerary):
    """ Registers InputData.Itinerary itinerary to input_data.
    Will assign id_ if needed. Will check that id_ is correct on registration.
    Registers all arcs by calling register_arc if id_ is not assigned.
    Consistent when arc is already registered.
    """
    if itinerary.id_ is None:
        logging.info("register itinerary {0} called".format(len(input_data.array_itineraries)))
        for arc in itinerary.ordered_arcs:
            register_arc(input_data, config, random_container, arc)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_itineraries, itinerary)


def register_allotment_entry(input_data: InputData,
                             config: GenerationConfig,
                             random_container: RandomContainer,
                             allotment_entry: AllotmentEntry):
    """ Will assign id to the new allotment entry.
    Calls register_itinerary if id for allotment entry is not assigned.
    """
    if allotment_entry.id_ is None:
        logging.info("register allotment_entry {0} called; for itinerary {1}".format(
            len(input_data.array_allotment_entries), allotment_entry.itinerary.id_))
        register_itinerary(input_data, config, random_container, allotment_entry.itinerary)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_allotment_entries, allotment_entry)


def register_allotment(input_data: InputData,
                       config: GenerationConfig,
                       random_container: RandomContainer,
                       allotment: Allotment):
    """ Will assign id to the new allotment and add to input_data.
    Registration performs consistency check if id is already assigned.
    Calls register_allotment_entry if id is not assigned.
    """
    if allotment.id_ is None:
        logging.info("register allotment {0} is called".format(len(input_data.array_allotments)))
        for entry in allotment.entries:
            register_allotment_entry(input_data, config, random_container, entry)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_allotments, allotment)

# Main functions.


def fill_lease_cost(input_data: InputData,
                    config: GenerationConfig,
                    random_container: RandomContainer):
    """Fills lease cost using RV from random_container."""
    rv_container = random_container.economic_rv_container
    input_data.lease_cost = rv_container.lease_cost_rv.generate()


def compute_distance_matrix(input_data: InputData,
                            config: GenerationConfig,
                            random_container: RandomContainer):
    """ Computes distance_matrix in input_data
    using array_point2d_geometry from input_data.
    Usual Euclidean distance is used.
    """
    geometry_2d = input_data.array_point2d_geometry
    distance_matrix = [
        [0. for __ in range(len(geometry_2d))]
        for ___ in range(len(geometry_2d))
    ]
    for first_id, first_point in enumerate(geometry_2d):
        for second_id, second_point in enumerate(geometry_2d):
            dx = first_point.x - second_point.x
            dy = first_point.y - second_point.y
            distance = math.sqrt(dx * dx + dy * dy)
            distance_matrix[first_id][second_id] = distance
    input_data.distance_matrix = distance_matrix


def fill_port_array(input_data: InputData,
                    config: GenerationConfig,
                    random_container: RandomContainer):
    """ Fills ports in input_data."""
    for port_id in range(config.port_config.PORT_COUNT):
        port = _generate_random_port(input_data, config, random_container)
        register_port(input_data, config, random_container, port)


def fill_geography_and_coordinates(input_data: InputData,
                                   config: GenerationConfig,
                                   random_container: RandomContainer):
    """ Fills geography and coordinates
    in input_data for each port.
    """
    port_config = config.port_config
    geometry_rv_container = random_container.geometry_rv_container
    assert(port_config.GEOGRAPHY_COUNT == 2)

    input_data.geography_to_port = [[], []]
    first_geo_amount = geometry_rv_container.geography_amount_rv.generate()

    input_data.geography_to_port[0] = list(range(first_geo_amount))
    input_data.geography_to_port[1] = list(range(first_geo_amount, port_config.PORT_COUNT))

    array_coord = []
    x_coord_generator = [geometry_rv_container.x_left_coord_rv,
                         geometry_rv_container.x_right_coord_rv]
    port_index = 0
    for geo_type in range(port_config.GEOGRAPHY_COUNT):
        for index in range(len(input_data.geography_to_port[geo_type])):
            array_coord.append(Point2D(
                x_coord_generator[geo_type].generate(),
                geometry_rv_container.y_coord_rv.generate()))
            input_data.array_ports[port_index].geography = geo_type
            port_index += 1

    input_data.array_point2d_geometry = array_coord


def fill_spot_geography_coefficient(input_data: InputData,
                                    config: GenerationConfig,
                                    random_container: RandomContainer):
    """ Assigns geography coefficient for spot market in input_data.
    Uses according fields in config.
    """
    input_data.pricing_spot_geography_coefficient = config.PRICING_SPOT_GEOGRAPHY_COEFF
    input_data.capacity_spot_geography_coefficient = config.CAPACITY_SPOT_GEOGRAPHY_COEFF


def fill_allotment_geography_coefficient(input_data: InputData,
                                         config: GenerationConfig,
                                         random_container: RandomContainer):
    """ Assigns geography coefficient for allotments in input_data.
    Uses according fields in config.
    """
    input_data.pricing_allotment_geography_coefficient = config.PRICING_LONG_GEOGRAPHY_COEFF
    input_data.capacity_allotment_geography_coefficient = config.CAPACITY_LONG_GEOGRAPHY_COEFF


def fill_vessel_data_array(input_data: InputData,
                           config: GenerationConfig,
                           random_container: RandomContainer):
    """ Creates vessels in input_data. """
    for vessel_id in range(config.vessel_config.VESSEL_COUNT):
        vessel = _generate_random_vessel(input_data, config, random_container)
        register_vessel(input_data, config, random_container, vessel)


def compute_vessels_in_port(input_data: InputData,
                            config: GenerationConfig,
                            random_container: RandomContainer):
    """ Fills input_data.vessels_in_port. Assumes that
    input_data.array_vessels is built, and ways are filled."""
    input_data.vessels_in_port = [set() for _ in input_data.array_ports]
    for vessel in input_data.array_vessels:
        way = vessel.way
        for port_id in way:
            input_data.vessels_in_port[port_id].add(vessel)


def fill_schedules(input_data: InputData,
                   config: GenerationConfig,
                   random_container: RandomContainer):
    """ Fills schedules in Input Data in general way."""
    fill_schedules_using_way_generator(
        input_data,
        config,
        random_container,
        lambda input_data_var, config_var, random_container_var,  vessel_id:
            _generate_random_way(input_data_var, config_var, random_container_var)
    )


def fill_schedules_cycles_debug(input_data: InputData,
                                config: GenerationConfig,
                                random_container: RandomContainer,
                                cycle_count: int):
    """ Fills schedules in Input Data, where vessel ways are cycles
    intersecting in single point.
    """
    array_cycles = _generate_ways_for_joined_cycles(input_data, config, random_container, cycle_count)
    fill_schedules_using_way_generator(
        input_data,
        config,
        random_container,
        lambda input_data_var, config_var, random_container_var, vessel_id:
            array_cycles[vessel_id]
    )


def make_arcs_from_nodes(path_nodes: list, vessel_id):
    prev_node = None
    arc_array = []
    for node in path_nodes:
        if prev_node is not None:
            arc_type = None
            if node.type_ is NodeType.arrival:
                arc_type = ArcType.travel
            elif node.type_ is NodeType.departure:
                arc_type = ArcType.wait
            arc = Arc(prev_node, node, arc_type, vessel_id)
            arc_array.append(arc)
        prev_node = node
    return arc_array


def fill_schedules_using_way_generator(
        input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer, way_generator):
    """ Fills schedules in input_data. Requires distance matrix, ports
    and vessels initialization in  input_data.
    Uses way_generator to generate vessel ways.
    """
    rv_container = random_container.vessel_rv_container
    distance_matrix = input_data.distance_matrix
    vessel_config = config.vessel_config

    for vessel_id in range(config.vessel_config.VESSEL_COUNT):
        way = way_generator(input_data, config, random_container, vessel_id)
        input_data.array_vessels[vessel_id].way = way

        #  Building schedule for the initial period(s).
        path_nodes = []
        previous_port = None
        vessel_data = input_data.array_vessels[vessel_id]
        initial_time = config.event_config.DEPARTURE_SHIFT
        passed_time = initial_time + rv_container.shift_rv.generate()
        for index, current_port in enumerate(way):
            arrival_node = Node(current_port, passed_time, NodeType.arrival)
            if previous_port is not None:
                distance = distance_matrix[previous_port][current_port]
                time_taken = distance / vessel_data.speed_avg
                arrival_node.real_time += time_taken
                passed_time += time_taken
                path_nodes.append(arrival_node)
            passed_time += rv_container.wait_rv.generate()
            depart_node = Node(current_port, passed_time, NodeType.departure)
            if index + 1 != len(way):
                path_nodes.append(depart_node)
            previous_port = current_port

        # Expanding initial period until the end of time horizon.
        periods_taken = math.ceil((passed_time - initial_time) / config.vessel_config.SINGLE_PERIOD)
        expansion_count = int(config.vessel_config.FULL_TIME_PERIOD /
                              (periods_taken * config.vessel_config.SINGLE_PERIOD))
        nodes_in_period = len(path_nodes)
        for period_count in range(1, expansion_count):
            for node_id in range(nodes_in_period):
                initial_node = path_nodes[node_id]
                expanded_node = Node(
                    initial_node.port_id, initial_node.real_time +
                    period_count * config.vessel_config.SINGLE_PERIOD,
                    initial_node.type_)
                path_nodes.append(expanded_node)

        # Building arcs corresponding to path_nodes.
        arc_array = make_arcs_from_nodes(path_nodes, vessel_id)
        path = VesselPath(arc_array, vessel_id)
        register_path(input_data, config, random_container, path)


def compute_node_structure(input_data: InputData,
                           config: GenerationConfig,
                           random_container: RandomContainer):
    """ Computes node structure of input_data.
    Builds time_sorted_nodes, arrival_nodes_to_port, departure_nodes_from_port."""
    input_data.time_sorted_nodes = sorted(
        input_data.array_nodes, key=cmp_to_key(lambda f, s: f.real_time - s.real_time))
    input_data.arrival_nodes_to_port = [[] for _ in input_data.array_ports]
    input_data.departure_nodes_from_port = [[] for _ in input_data.array_ports]
    for node in input_data.time_sorted_nodes:
        port_id = node.port_id
        if node.type_ is NodeType.arrival:
            input_data.arrival_nodes_to_port[port_id].append(node)
        else:
            input_data.departure_nodes_from_port[port_id].append(node)


def compute_arc_structure(input_data: InputData,
                          config: GenerationConfig,
                          random_container: RandomContainer):
    """ Computes arc structure for input_data. It is assumed that input_data
    contains array_arcs, but does not contain reload arcs (i.e.
    this function launched after creating schedules, but before
    creating itineraries).
    """
    input_data.wait_arcs_from_node = [[] for __ in input_data.array_nodes]
    input_data.travel_arcs_from_node = [[] for __ in input_data.array_nodes]
    input_data.reload_arcs_from_node = [[] for __ in input_data.array_nodes]
    input_data.arcs_from_node = [[] for __ in input_data.array_nodes]
    for arc in input_data.array_arcs:
        from_node = arc.from_node
        if arc.type_ is ArcType.travel:
            input_data.travel_arcs_from_node[from_node.id_].append(arc)
        elif arc.type_ is ArcType.wait:
            input_data.wait_arcs_from_node[from_node.id_].append(arc)
        else:
            raise ValueError("At this stage arc is not supposed to be of" +
                             "reload type.")


def compute_itineraries(input_data: InputData,
                        config: GenerationConfig,
                        random_container: RandomContainer):
    """ Computes itineraries for input_data.
    Uses looking forward on config.vessel_config.FORWARD_LOOK
    in real time.
    """
    port_count = len(input_data.array_ports)
    vessel_config = config.vessel_config
    port_stats = None
    for order_index, initial_node in enumerate(input_data.time_sorted_nodes):
        # Create itineraries starting from departure node initial_node.
        if initial_node.type_ is NodeType.departure:
            port_stats = [(config.INFINITY, None) for port_id in range(port_count)]
            port_stats[initial_node.port_id] = (initial_node.real_time, None)
            for next_index in range(order_index, len(input_data.time_sorted_nodes)):
                # Next node is used for relaxation below.
                # Break if too much time passed.
                next_node = input_data.time_sorted_nodes[next_index]
                if (next_node.real_time - initial_node.real_time >
                        vessel_config.FORWARD_LOOK):
                    break
                # If relaxation is feasible (we have arrival to port
                # mentioned in next_node before time of next_node),
                # do relaxation with _update_port_visiting.
                if port_stats[next_node.port_id][0] <= next_node.real_time:
                    for arc in input_data.travel_arcs_from_node[next_node.id_]:
                        _update_port_visiting(input_data, config, random_container, port_stats, arc)
            # Restore itineraries starting from initial_node to all other ports.
            _restore_itineraries(input_data, config, random_container, port_stats)

def compute_arc_costs(input_data: InputData,
                      config: GenerationConfig,
                      random_container: RandomContainer):
    """ Compute arc costs per TEU as sum of loading, off-loading,
    storage, lease, travelling costs. Writes all to input_data.
    Requires: arcs, ports, nodes, vessels in input_data.
    """
    for arc in input_data.array_arcs:
        spent_time = arc.to_node.real_time - arc.from_node.real_time
        lease_pay = input_data.lease_cost * spent_time
        if arc.type_ is ArcType.reload:
            port_id = arc.to_node.port_id
            port = input_data.array_ports[port_id]
            loading_costs = port.off_load_cost + port.load_cost
            wait_cost = port.storage_cost * spent_time
            arc.cost = wait_cost + loading_costs + lease_pay
        elif arc.type_ is ArcType.wait:
            arc.cost = lease_pay
        elif arc.type_ is ArcType.travel:
            vessel_id = arc.vessel_id
            vessel_speed = input_data.array_vessels[vessel_id].speed_avg
            distance = vessel_speed * spent_time
            cost_per_mile = config.economic_config.COST_PER_MILE
            arc.cost = distance * cost_per_mile + lease_pay
        # Assume in experiment that cost for empty container is
        # the same as the cost of non-empty container.
        arc.empty_cost = arc.cost


def adjust_hiring_costs_by_geography(input_data: InputData,
    config: GenerationConfig, rv_container: RandomContainer):
    """
    Increase hiring cost so that it would be cheaper to hire and transport empty TEU,
    than to hire it in destination port. High hiring costs should appear only in more expensive geographies.
    The greater hiring cost is, the less off-hiring cost becomes.
    """
    used = [False for __ in input_data.array_ports]
    k = config.port_config.HIRING_ADJUST_COEF

    for arc in input_data.array_arcs:
        from_port = input_data.array_ports[arc.from_node.port_id]
        to_port = input_data.array_ports[arc.to_node.port_id]
        gcost = input_data.pricing_allotment_geography_coefficient

        new_cost = arc.empty_cost + from_port.hiring_cost
        new_hcost =  k * new_cost + rv_container.port_rv_container.hiring_cost_rv.generate()
        new_off_hcost = k *  new_cost + rv_container.port_rv_container.off_hiring_cost_rv.generate()

        if gcost[from_port.geography][to_port.geography] > gcost[to_port.geography][from_port.geography]:
            if not used[to_port.id_]:
                to_port.hiring_cost = new_hcost
            if not used[from_port.id_]:
                from_port.off_hiring_cost = new_off_hcost
        else:
            if not used[from_port.id_]:
                from_port.hiring_cost = new_hcost
            if not used[to_port.id_]:
                to_port.off_hiring_cost = new_off_hcost

        used[from_port.id_] = True
        used[to_port.id_] = True


def compute_itinerary_costs(input_data: InputData,
                            config: GenerationConfig,
                            random_container: RandomContainer):
    """ Computes cost of complete itinerary per-TEU.
    Uses data computed by compute_arc_costs.
    """
    array_ports = input_data.array_ports
    power_ratio = config.economic_config.COST_RATIO_POWER
    for itinerary in input_data.array_itineraries:
        source_port = array_ports[itinerary.ordered_arcs[0].from_node.port_id]
        destination_port = array_ports[itinerary.ordered_arcs[-1].to_node.port_id]
        moving_costs = source_port.load_cost + destination_port.off_load_cost
        itinerary.cost = float(moving_costs)
        itinerary.empty_cost = float(moving_costs)
        for arc in itinerary.ordered_arcs:
            itinerary.cost += arc.cost
            itinerary.empty_cost += arc.empty_cost
        itinerary.cost = itinerary.cost ** power_ratio
        itinerary.empty_cost = itinerary.cost ** power_ratio


def compute_itinerary_decline_costs(input_data: InputData,
                                    config: GenerationConfig,
                                    random_container: RandomContainer):
    """ Computes decline cost for itinerary per-TEU.
    """
    for itinerary in input_data.array_itineraries:
        itinerary.decline_cost = (config.economic_config.DECLINE_COST_RATIO *
                                  itinerary.cost)


def compute_itinerary_structure(input_data: InputData,
                                config: GenerationConfig,
                                random_container: RandomContainer):
    """ Computes itineraries from arc, itineraries to arc, and
    itineraries containing arc. Writes all this to input_data.
    """
    array_arcs = input_data.array_arcs
    input_data.itineraries_from_arc = [list() for _ in range(len(array_arcs))]
    input_data.itineraries_to_arc = [list() for _ in range(len(array_arcs))]
    input_data.itineraries_containing_arc = [list() for _ in range(len(array_arcs))]
    for itinerary in input_data.array_itineraries:
        initial_arc = itinerary.ordered_arcs[0]
        input_data.itineraries_from_arc[initial_arc.id_].append(itinerary)
        final_arc = itinerary.ordered_arcs[-1]
        input_data.itineraries_to_arc[final_arc.id_].append(itinerary)
        for arc in itinerary.ordered_arcs:
            input_data.itineraries_containing_arc[arc.id_].append(itinerary)


def fill_itinerary_prepared_capacity(input_data: InputData,
                                     config: GenerationConfig,
                                     random_container: RandomContainer):
    """ Computes prepared capacity for itinerary.
    Prepared capacity is computed via _get_bottleneck_divided_capacity.
    """
    for itinerary in input_data.array_itineraries:
        itinerary.prepared_capacity = _get_bottleneck_divided_capacity(
            input_data, config, random_container, itinerary
        )


def fill_itinerary_spot_return_price(input_data: InputData,
                                     config: GenerationConfig,
                                     random_container: RandomContainer):
    """ Computes fixed return price in case of spot market cancellation
    for each itinerary. This price is fixed and does not depend on the
    price customer paid at buying.
    """
    economic_config = config.economic_config
    sensitivity_power = economic_config.SENSITIVITY_RATIO_POWER
    for itinerary in input_data.array_itineraries:
        source_port = input_data.array_ports[itinerary.ordered_arcs[0].from_node.port_id]
        destination_port = input_data.array_ports[itinerary.ordered_arcs[-1].to_node.port_id]
        k_geography = input_data.pricing_spot_geography_coefficient[source_port.geography][
            destination_port.geography]
        basic_cost = itinerary.cost
        inverse_sensitivity = k_geography * itinerary.cost ** sensitivity_power
        basic_price = basic_cost + inverse_sensitivity
        itinerary.return_price = economic_config.SPOT_RETURN_RATIO * basic_price


def fill_itinerary_show_rv(input_data: InputData,
                           config: GenerationConfig,
                           random_container: RandomContainer):
    """ Fills Spot Market show rates for itineraries. """
    rv_container = random_container.economic_rv_container
    for itinerary in input_data.array_itineraries:
        show_proba = rv_container.spot_show_ratio_generator_rv.generate()
        itinerary.show_rv_func = ShowRate(show_proba)


def _get_bottleneck_divided_capacity(input_data: InputData,
                                     config: GenerationConfig,
                                     random_container: RandomContainer,
                                     itinerary: Itinerary):
    """ Computes bottleneck divided capacity --- minimal arc capacity
    divided on the number of itineraries using that arc, among all
    arcs of itinerary itinerary.
    """
    bottleneck_capacity = config.INFINITY
    for arc in itinerary.ordered_arcs:
        if arc.vessel_id is not None:  # Only travel arcs are considered.
            vessel = input_data.array_vessels[arc.vessel_id]
            using_cnt = len(input_data.itineraries_containing_arc[arc.id_])
            average_capacity = vessel.capacity / using_cnt
            bottleneck_capacity = min(bottleneck_capacity, average_capacity)
    return bottleneck_capacity


def fill_allotment_entries(input_data: InputData,
                           config: GenerationConfig,
                           random_container: RandomContainer):
    """ Creates allotment entries and writes them to input_data."""
    rv_container = random_container.economic_rv_container
    sensitivity_power = config.economic_config.SENSITIVITY_RATIO_POWER
    for itinerary in input_data.array_itineraries:
        # Amount of allotment entries for itinerary.
        count = rv_container.allotment_entry_count_rv.generate()
        # Considered capacity.
        if count > 0:
            # Prepare values for allotment entry generation.
            source_port = input_data.array_ports[itinerary.ordered_arcs[0].from_node.port_id]
            destination_port = input_data.array_ports[itinerary.ordered_arcs[0].to_node.port_id]
            k_geography_pricing = input_data.pricing_allotment_geography_coefficient[source_port.geography][
                destination_port.geography]
            k_geography_capacity = input_data.capacity_allotment_geography_coefficient[source_port.geography][
                destination_port.geography]
            capacity_to_use = int(k_geography_capacity * itinerary.prepared_capacity + 1)
            basic_cost = itinerary.cost
            inverse_sensitivity = k_geography_pricing * itinerary.cost ** sensitivity_power
            capacity_per_entry = int(capacity_to_use / count + 1)
            basic_price = basic_cost + inverse_sensitivity * capacity_per_entry
            demand = None
            if config.LONG_DEMAND_TYPE is DemandType.exponential:
                demand = demand_factory_method(
                    DemandType.exponential,
                    capacity_per_entry * math.exp(basic_price / (basic_price - basic_cost)),
                    1. / (basic_price - basic_cost)
                )
            elif config.LONG_DEMAND_TYPE is DemandType.linear:
                demand = demand_factory_method(
                    DemandType.linear,
                    capacity_per_entry * (2 + basic_cost / (basic_price - basic_cost)),
                    - capacity_per_entry / (basic_price - basic_cost)
                )
            # Generating allotment entries.
            for _ in range(count):
                allotment_entry = AllotmentEntry()
                final_price = basic_price + rv_container.allotment_price_fluctuation_rv.generate()
                allotment_entry.price = final_price
                cancel_return = final_price * config.economic_config.LONG_RETURN_RATIO
                allotment_entry.cancellation_price = final_price - cancel_return
                allotment_entry.itinerary = itinerary
                allotment_entry.product_amount = demand.get_rv(final_price).generate()
                show_proba = rv_container.long_show_ratio_generator_rv.generate()
                show_rate = ShowRate(show_proba)
                allotment_entry.show_rv = show_rate.get_show_rv(allotment_entry.product_amount)
                register_allotment_entry(input_data, config, random_container, allotment_entry)


def compute_allotment_entries_from_arc(input_data: InputData,
                                       config: GenerationConfig,
                                       random_container: RandomContainer):
    """ Computes allotment entries starting from arc, for each arc in
    input_data. Writes result to input_data.allotment_entries_from_arc.
    """
    input_data.allotment_entries_from_arc = [[] for _ in input_data.array_arcs]
    for allotment in input_data.array_allotment_entries:
        starting_arc = allotment.itinerary.ordered_arcs[0]
        input_data.allotment_entries_from_arc[starting_arc.id_].append(allotment)


def compute_allotment_entries_containing_arc(input_data: InputData,
                                             config: GenerationConfig,
                                             random_container: RandomContainer):
    """ Computes allotment entries containing arc, for each arc in
    input_data. Writes result to input_data.allotment_entries_containing_arc.
    """
    input_data.allotment_entries_containing_arc = [[] for _ in input_data.array_arcs]
    for allotment_entry in input_data.array_allotment_entries:
        itinerary = allotment_entry.itinerary
        for arc in itinerary.ordered_arcs:
            input_data.allotment_entries_containing_arc[arc.id_].append(allotment_entry)


def compute_allotment_entries_for_itinerary(input_data: InputData,
                                            config: GenerationConfig,
                                            random_container: RandomContainer):
    """ Computes allotment entries for itineraries in input_data.
    Writes result to input_data.allotment_entries_for_itinerary.
    """
    input_data.allotment_entries_for_itinerary = [[] for _ in input_data.array_itineraries]
    for allotment_entry in input_data.array_allotment_entries:
        itinerary = allotment_entry.itinerary
        input_data.allotment_entries_for_itinerary[itinerary.id_].append(allotment_entry)


def fill_allotments(input_data: InputData,
                    config: GenerationConfig,
                    random_container: RandomContainer):
    """ Forms allotments based on input_data.array_allotment_entries.
    Registers them to input_data.
    """
    entries_to_use = [_ for _ in input_data.array_allotment_entries]
    np.random.shuffle(entries_to_use)
    economic_rv_container = random_container.economic_rv_container

    while len(entries_to_use) > 0:  # Everything should go to some allotment.
        allotment_size = economic_rv_container.allotment_size_rv.generate()
        allotment = Allotment()
        # Ids already in allotment.
        itinerary_ids = set()
        # Stop when used all, or itinerary repeated, or allotment length reached.
        while (len(entries_to_use) > 0 and entries_to_use[-1].itinerary.id_
                not in itinerary_ids and len(allotment.entries) < allotment_size):
            entry = entries_to_use.pop()
            itinerary_ids.add(entry.itinerary.id_)
            allotment.add_entry(entry)
        register_allotment(input_data, config, random_container, allotment)


def compute_groups(input_data: InputData,
                   config: GenerationConfig,
                   random_container: RandomContainer):
    """ Computes groups of allotments, such that only one allotment
    from group can be selected.
    """
    allotment_ids = list(range(len(input_data.array_allotments)))
    np.random.shuffle(allotment_ids)
    economic_rv_container = random_container.economic_rv_container
    input_data.select_one_groups = list()
    while len(allotment_ids) > 0:
        group_size = economic_rv_container.group_size_rv.generate()
        group_size = min(group_size, len(allotment_ids))
        group_allotment_ids = []
        for _ in range(group_size):
            group_allotment_ids.append(allotment_ids.pop())
        input_data.select_one_groups.append(group_allotment_ids)


def compute_events(input_data: InputData,
                   config: GenerationConfig,
                   random_container: RandomContainer):
    """ Computes events and writes them to input_data.
        Event types are mentioned in InputData.EventType.
    """
    event_config = config.event_config

    # Here pricing_stages[price_day] reflects
    # itineraries that are priced since price_day
    # until cut-off.
    if config.USE_PRICING_STAGES:
        pricing_events = [None for _ in range(event_config.TIME_MAX + 1)]
    else:
        pricing_stages = [[] for _ in range(event_config.TIME_MAX + 1)]

    current_events = []
    itineraries_from_arc = input_data.itineraries_from_arc
    itineraries_to_arc = input_data.itineraries_to_arc

    single_day = 1.0
    for arc in input_data.array_arcs:

        # Arrival and cut-off. Pricing will be processed
        # later, pre-processing for pricing is done with pricing_stages.
        if arc.type_ is ArcType.travel:
            if len(itineraries_to_arc[arc.id_]) > 0:
                event_arrival = _compute_event_arrival(
                    input_data, config, random_container, arc)
                current_events.append(event_arrival)
            if len(itineraries_from_arc[arc.id_]) > 0:
                event_cut_off = _compute_event_cutoff(
                    input_data, config, random_container, arc)
                current_events.append(event_cut_off)

                # Do pre-processing for pricing. Write ids of itineraries
                # to be priced into related places of pricing_stages.
                cut_off_next_day = int(single_day + event_cut_off.real_time)
                pricing_shift = event_config.START_PRICING_SHIFT
                stages_count = event_config.PRICING_STAGES
                price_move = max(single_day, int(pricing_shift / stages_count))
                for index_stage in range(stages_count):
                    shift_stage = price_move * (index_stage + 1)
                    pricing_time = cut_off_next_day - shift_stage

                    assert ((pricing_time <= (event_config.TIME_MAX + 1)) and (pricing_time >= 0)), "pricing_time = {}".format(pricing_time)
                    if config.USE_PRICING_STAGES: # update pricing events
                        if pricing_events[pricing_time] is None:
                            pricing_events[pricing_time] = Event(EventType.pricing, pricing_time, related_itinerary_ids=[])
                            pricing_events[pricing_time].duration = 0.0
                        pricing_events[pricing_time].related_itinerary_ids += [it.id_ for it in itineraries_from_arc[arc.id_]]
                        pricing_events[pricing_time].pricing_durations += [price_move] * len(itineraries_from_arc[arc.id_])
                    else:   # update pricing stages
                        pricing_stages[pricing_time] += itineraries_from_arc[arc.id_]

    if config.USE_PRICING_STAGES:
        current_events += [el for el in pricing_events if el]
    # Array current_events required to be sorted by time for
    # function _perform_pricing_merge.
    current_events.sort(key=lambda this_event: this_event.real_time)
    if config.USE_PRICING_STAGES:
        final_events = current_events
    else:
        final_events = _perform_pricing_merge(input_data, config, random_container,
                current_events, pricing_stages)
    # Assign relative times.
    for index, event in enumerate(final_events):
        event.relative_time = index
    input_data.array_events = final_events


def compute_pricing_event_durations(input_data: InputData,
                                    config: GenerationConfig,
                                    random_container: RandomContainer):
    """ Computes durations for pricing events. """
    last_pricing_time = config.event_config.TIME_MAX
    for event in reversed(input_data.array_events):
        if event.type_ is EventType.pricing:
            event.duration = last_pricing_time - event.real_time
            last_pricing_time = event.real_time


def fill_spot_market_demand(input_data: InputData,
                            config: GenerationConfig,
                            random_container: RandomContainer):
    """ Fills spot market demand for each event for each itinerary."""
    # Prepare short names.
    economic_config = config.economic_config
    sensitivity_power = economic_config.SENSITIVITY_RATIO_POWER

    # Compute pricing durations for each itinerary.
    itinerary_pricing_durations = [0.0 for _ in input_data.array_itineraries]
    for event in input_data.array_events:
        if event.type_ is EventType.pricing:
            for i, id_itinerary in enumerate(event.related_itinerary_ids):
                if config.USE_PRICING_STAGES:
                    itinerary_pricing_durations[id_itinerary] += event.pricing_durations[i]
                else:
                    itinerary_pricing_durations[id_itinerary] += event.duration

    # Now assign spot demand for each itinerary for each event.
    for event in input_data.array_events:
        event.demands = []
        if event.type_ is EventType.pricing:
            for i, id_itinerary in enumerate(event.related_itinerary_ids):
                itinerary = input_data.array_itineraries[id_itinerary]
                pricing_duration = itinerary_pricing_durations[id_itinerary]
                source_port = input_data.array_ports[itinerary.ordered_arcs[0].from_node.port_id]
                destination_port = input_data.array_ports[itinerary.ordered_arcs[0].to_node.port_id]
                # Capacity taken by event is proportional to event duration.
                k_geography_capacity = input_data.capacity_spot_geography_coefficient[
                        source_port.geography][destination_port.geography]
                if config.USE_PRICING_STAGES:
                    capacity_for_event = int(itinerary.prepared_capacity * k_geography_capacity
                                         * event.pricing_durations[i] / pricing_duration + 1)
                else:
                    capacity_for_event = int(itinerary.prepared_capacity * k_geography_capacity
                                         * event.duration / pricing_duration + 1)
                k_geography_pricing = input_data.pricing_spot_geography_coefficient[
                        source_port.geography][destination_port.geography]
                inverse_sensitivity = k_geography_pricing * itinerary.cost ** sensitivity_power
                basic_cost = itinerary.cost
                basic_price = basic_cost + capacity_for_event * inverse_sensitivity

                if config.SPOT_DEMAND_TYPE is DemandType.exponential:
                    event.demands.append(demand_factory_method(
                        DemandType.exponential,
                        capacity_for_event * math.exp(basic_price / (basic_price - basic_cost)),
                        1. / (basic_price - basic_cost)))

                elif config.SPOT_DEMAND_TYPE is DemandType.linear:
                    event.demands.append(demand_factory_method(
                        DemandType.linear,
                        capacity_for_event * (2. + basic_cost/  (basic_price - basic_cost)),
                        - capacity_for_event / (basic_price - basic_cost)))

# Service functions.


def _generate_random_port(input_data: InputData,
                          config: GenerationConfig,
                          random_container: RandomContainer) -> Port:
    """ Generates random port based on information given in random_container. """
    port: Port = Port()
    rv_container: RandomContainer.PortRVContainer = random_container.port_rv_container
    port.hiring_cost = rv_container.hiring_cost_rv.generate()
    port.off_hiring_cost = rv_container.off_hiring_cost_rv.generate()
    port.load_cost = rv_container.load_cost_rv.generate()
    port.off_load_cost = rv_container.off_load_cost_rv.generate()
    port.initial_container_count = rv_container.initial_container_count_rv.generate()
    port.storage_cost = rv_container.storage_cost_rv.generate()
    port.final_container_count = rv_container.final_container_count_rv.generate()
    return port


def _generate_random_vessel(
        input_data: InputData,
        config: GenerationConfig,
        random_container: RandomContainer) -> VesselData:
    """ Generates random VesselData with way = None
    (assumed to be filled later, e.g. in fill_schedules).
    Initializes speed and capacity.
    """
    vessel_data = VesselData()
    rv_container = random_container.vessel_rv_container
    vessel_data.capacity = rv_container.teu_rv.generate()
    vessel_data.speed_avg = rv_container.speed_rv.generate()
    return vessel_data


def _generate_ways_for_joined_cycles(
        input_data: InputData,
        config: GenerationConfig,
        random_container: RandomContainer,
        cycle_count: int):
    """ Creates cycle_count cycles intersecting in one port.
    Returns array containing these cycles."""
    geo_port_array = []
    for geo_type in range(config.port_config.GEOGRAPHY_COUNT):
        for port in input_data.geography_to_port[geo_type]:
            geo_port_array.append((geo_type, port))
    geo_port_array.sort()
    geo_port_array.reverse()
    common_port_pair = geo_port_array.pop()
    assert(len(geo_port_array) >= cycle_count), \
        "geo_array_len = {0}, not >=, cycle_count = {1}".format(geo_port_array, cycle_count)
    ways = [[common_port_pair] for _ in range(cycle_count)]
    np.random.shuffle(geo_port_array)
    index = 0
    for port_pair in geo_port_array:
        index %= cycle_count
        ways[index].append(port_pair)
    for index in range(cycle_count):
        ways[index].sort()
        ways[index] = [ways[index][i][1] for i in range(len(ways[index]))]
    for index in range(cycle_count, config.vessel_config.VESSEL_COUNT):
        ways.append(list(ways[index % cycle_count]))
    return ways


def _generate_random_way(
        input_data: InputData,
        config: GenerationConfig,
        random_container: RandomContainer):
    """ Creates and returns single random way going between
    two geographies. """
    g1 = np.random.choice(input_data.geography_to_port[0])
    g2 = np.random.choice(input_data.geography_to_port[1])
    g3 = np.random.choice(input_data.geography_to_port[1])
    g4 = np.random.choice(input_data.geography_to_port[0])
    vessel_rv_container = random_container.vessel_rv_container
    geo_0_len = vessel_rv_container.way_len_rv.generate()
    geo_1_len = vessel_rv_container.way_len_rv.generate()
    way_append = [[g1, g2], [g3, g4]]
    way = []
    geo_len = [geo_0_len, geo_1_len]
    for geo_type in range(config.port_config.GEOGRAPHY_COUNT):
        for _ in range(geo_len[geo_type]):
            next_port = np.random.choice(input_data.geography_to_port[geo_type])
            if len(way) == 0 or next_port != way[-1]:
                way.append(next_port)
        for next_port in way_append[geo_type]:
            if len(way) == 0 or next_port != way[-1]:
                way.append(next_port)
    return way


def _update_port_visiting(
        input_data: InputData,
        config: GenerationConfig,
        random_container: RandomContainer,
        port_stats, arc: Arc):
    """ Performs relaxation for compute_itineraries
    in port_stats by Arc arc.
    """
    destination_node = arc.to_node
    assert(arc.to_node.type_ is NodeType.arrival)
    id_destination_port = arc.to_node.port_id
    prev_value = port_stats[id_destination_port]
    this_value = (destination_node.real_time, arc)
    if this_value[0] < prev_value[0]:
        port_stats[id_destination_port] = this_value


def _restore_itineraries(input_data: InputData,
                         config: GenerationConfig,
                         random_container: RandomContainer,
                         port_stats: list):
    """ Restores itineraries from port_stats built in compute_itineraries.
    Format of port_stats: length = amount of ports, each entry represents
    data related to port. This data consists of two fields: (time, arc).
    Time is the least possible time to reach the port. And arc represents
    the way this port was reached.
    """

    port_config = config.port_config
    # Add index to tuple to store initial index (representing port) after sorting.
    for index, stats in enumerate(port_stats):
        port_stats[index] = (stats[0], stats[1], index)
    time_sorted_stats = sorted(port_stats, key=lambda this_entry: this_entry[0])

    # We will restore itineraries in the increasing order of time to reach destination.
    # Suppose that last arc a goes from port p to port q. If itinerary for port p is already
    # built, we can just append arc a to it and get itinerary for port q.
    # If we consider ports in the increasing order of their reaching times, we can
    # use this property.
    arcs_itinerary_way = [None for _ in range(len(port_stats))]
    for entry in time_sorted_stats:
        time, arc, id_port = entry
        assert(arc is None or arc.type_ is ArcType.travel)
        if arc is None and time != config.INFINITY:
            arcs_itinerary_way[id_port] = []
        elif arc is not None:
            id_departure_port = arc.from_node.port_id
            arcs_itinerary_way[id_port] = list(arcs_itinerary_way[id_departure_port])
            prev_state = port_stats[id_departure_port]
            prev_arc = prev_state[1]
            if prev_arc is not None:
                # Then append wait or reloading arc to the end of
                # arcs_itinerary_way[id_port]. This is required, becase
                # arc is of travel type.
                reload_from = prev_arc.to_node
                reload_to = arc.from_node
                # Used for trying to find wait arc from
                # node reload_from to node reload_to.
                waiting_end_nodes = [
                    out_arc.to_node for out_arc in
                    input_data.wait_arcs_from_node[reload_from.id_]
                ]
                if reload_to not in waiting_end_nodes:
                    # Create reload arc.
                    reload_arc = Arc(reload_from, reload_to, ArcType.reload)
                    arcs_itinerary_way[id_port].append(reload_arc)
                else:
                    # Use found wait arc.
                    arcs_itinerary_way[id_port].append(
                        input_data.wait_arcs_from_node[reload_from.id_][0]
                    )
            # Append last arc and create itinerary.
            arcs_itinerary_way[id_port].append(arc)
            itinerary = Itinerary()
            itinerary.ordered_arcs = arcs_itinerary_way[id_port]
            if random_container.economic_rv_container.store_itinerary_rv.generate() != 0:
                register_itinerary(input_data, config, random_container, itinerary)


def _compute_event_arrival(input_data: InputData,
                           config: GenerationConfig,
                           random_container: RandomContainer,
                           arc: Arc) -> Event:
    """ Creates arrival event based on arc of type ArcType.travel."""
    time_arrival = arc.to_node.real_time
    event_arrival = Event(
        EventType.arrival, time_arrival, arc, arc.to_node,
        related_itinerary_ids=[itinerary.id_ for itinerary in input_data.itineraries_to_arc[arc.id_]])
    event_arrival.duration = 0.
    return event_arrival


def _compute_event_cutoff(input_data: InputData,
                          config: GenerationConfig,
                          random_conatiner: RandomContainer,
                          arc: Arc) -> Event:
    """ Creates cut-off event based on arc of type ArcType.travel."""
    event_config = config.event_config
    time_departure = arc.from_node.real_time
    time_cut_off = time_departure - event_config.CUTOFF_SHIFT
    event_cut_off = Event(
        EventType.cutoff, time_cut_off, arc, arc.from_node,
        related_itinerary_ids=[itinerary.id_ for itinerary in input_data.itineraries_from_arc[arc.id_]])
    event_cut_off.duration = time_departure - time_cut_off
    return event_cut_off


TargetType = Enum('TargetType', 'event stage')


def _perform_pricing_merge(input_data: InputData,
                           config: GenerationConfig,
                           random_container: RandomContainer,
                           current_events: list,
                           pricing_stages: list):
    """
    Performs adding pricing events based on other events and pricing
    stages. Special parameters: current_events -- events without pricing events.
    Expected to be sorted by real time.
    Pricing stages (pricing_stages) -- list mapping (day) -> (itineraries to price).

    Returns list of sorted by real time events.
    """
    itineraries_on = set()
    final_events = []
    index_current_events, index_pricing_stage = 0, 0
    last_pricing_index = None
    while (index_current_events < len(current_events) or
            index_pricing_stage < len(pricing_stages)):
        # If no pricing happens on day index_pricing_stage,
        # go to the next day.
        while (index_pricing_stage < len(pricing_stages) and
                len(pricing_stages[index_pricing_stage]) == 0):
            index_pricing_stage += 1
        # Select which of events is earlier: next pricing or event
        # in current_events.
        candidates_to_process = []
        if index_current_events < len(current_events):
            event_next = current_events[index_current_events]
            time_next = event_next.real_time
            candidates_to_process.append((time_next, TargetType.event, event_next))
        if index_pricing_stage < len(pricing_stages):
            itinerary_list = pricing_stages[index_pricing_stage]
            time_next = index_pricing_stage
            candidates_to_process.append((time_next, TargetType.stage, itinerary_list))
        candidates_to_process.sort(key=lambda entry: entry[0])
        if len(candidates_to_process) == 0:
            continue

        # Depending on which event appears earlier,
        # add related events to final_events.
        state_now = candidates_to_process[0]
        if state_now[1] is TargetType.event:
            time_next, event_type, event_next = state_now
            # In case of cut-off pricing for some itineraries stops.
            # Therefore we create pricing event on the rest itineraries.
            if event_next.type_ is EventType.cutoff:
                itineraries_on = itineraries_on.difference(set(event_next.related_itinerary_ids))
                pricing_cutoff = math.floor(time_next)
                if len(itineraries_on) > 0:
                    pricing_event = Event(
                        EventType.pricing, pricing_cutoff,
                        related_itinerary_ids=list(itineraries_on))
                    pricing_event.real_time = pricing_cutoff
                    if last_pricing_index is not None:
                        last_pricing_event = final_events[last_pricing_index]
                        last_time = last_pricing_event.real_time
                        if last_time == pricing_cutoff:
                            final_events[last_pricing_index] = pricing_event
                        else:
                            last_pricing_index = len(final_events)
                            final_events.append(pricing_event)
            # Process current event.
            final_events.append(event_next)
            index_current_events += 1

        elif state_now[1] is TargetType.stage:
            # Create pricing event on current and new itineraries.
            # Then add it to final_events.
            itinerary_set = set(itinerary.id_ for itinerary in state_now[2])
            itineraries_on = itineraries_on.union(itinerary_set)
            pricing_event = Event(
                EventType.pricing, state_now[0],
                related_itinerary_ids=list(itineraries_on))
            last_pricing_index = len(final_events)
            final_events.append(pricing_event)
            index_pricing_stage += 1
    final_events.sort(key=lambda event: event.real_time)
    return final_events
