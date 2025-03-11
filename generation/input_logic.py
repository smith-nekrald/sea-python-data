""" Input Logic specifies API for Input Data generation on the granular level. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Type
from typing import Optional
from typing import List
from typing import Union
from typing import Set
from typing import Any
from typing import Literal
from typing import Callable
from typing import Tuple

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
from demand import AbstractDemand
from demand import LinearDemand
from demand import ExponentialDemand
from random_variable import RandomVariable


# Naming for further easier class creation.

EventType: Type[InputData.EventType] = InputData.EventType
NodeType: Type[InputData.NodeType] = InputData.NodeType
ArcType: Type[InputData.ArcType] = InputData.ArcType

Node: Type[InputData.Node] = InputData.Node
Event: Type[InputData.Event] = InputData.Event
Arc: Type[InputData.Arc] = InputData.Arc
Port: Type[InputData.Port] = InputData.Port
VesselData: Type[InputData.VesselData] = InputData.VesselData
VesselPath: Type[InputData.VesselPath] = InputData.VesselPath
Itinerary: Type[InputData.Itinerary] = InputData.Itinerary
Point2D: Type[InputData.Point2D] = InputData.Point2D
AllotmentEntry: Type[InputData.AllotmentEntry] = InputData.AllotmentEntry
Allotment: Type[InputData.Allotment] = InputData.Allotment


# Functions registering different objects of InputData.

def _register_object_routine(input_data: InputData,
                             config: GenerationConfig,
                             random_container: RandomContainer,
                             array_for_add: List[Any], object_to_add: Any) -> None:
    """  General routine for registering object.
    Object is added to array, and id is assigned if it is None.
    If id is not None, checks that object by id in array and
    current object are the same object.

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        array_for_add: The array to provide with the object.
        object_to_add: The object to supply with id (if needed) and add to the array.
    """
    if object_to_add.id_ is None:
        object_to_add.id_ = len(array_for_add)
        array_for_add.append(object_to_add)
    else:
        assert (array_for_add[object_to_add.id_] is object_to_add)


def register_node(input_data: InputData, config: GenerationConfig,
                  random_container: RandomContainer, node: Node) -> None:
    """ Registers InputData.Node to input_data. If node identifier is None, identifier is assigned.
    Else, consistency check is performed.

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        node: The node to add.
    """
    _register_object_routine(input_data, config, random_container,
                             input_data.array_nodes, node)


def register_port(input_data: InputData, config: GenerationConfig,
                  random_container: RandomContainer, port: Port) -> None:
    """ Registers InputData.Port to input_data. If port identifier is None, identifier is assigned.
    Else consistency check is performed.

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        port: The port to add.
    """
    _register_object_routine(input_data, config, random_container,
                             input_data.array_ports, port)


def register_vessel(input_data: InputData, config: GenerationConfig,
                    random_container: RandomContainer, vessel: VesselData) -> None:
    """ Registers InputData.VesselData to input_data.
    If vessel identifier is None, identifier is assigned. Else consistency check is performed.

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        vessel: The vessel to add.
    """
    _register_object_routine(input_data, config, random_container,
                             input_data.array_vessels, vessel)


def register_arc(input_data: InputData, config: GenerationConfig,
                 random_container: RandomContainer, arc: Arc) -> None:
    """ Registers InputData.Arc to input_data.
    Will assign required id to arc. Calls register_node if id is not assigned.

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        arc: The arc to register.
    """
    if arc.id_ is None:
        register_node(input_data, config, random_container, arc.from_node)
        register_node(input_data, config, random_container, arc.to_node)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_arcs, arc)


def register_path(input_data: InputData, config: GenerationConfig,
                  random_container: RandomContainer, path: VesselPath) -> None:
    """ Registers InputData.VesselPath to input_data.
    Will assign identifier if needed. Calls register_arc if path identifier is None (not assigned).

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        path: The vessel path to register.
    """
    if path.id_ is None:
        arc: Arc
        for arc in path.arcs_in_path:
            register_arc(input_data, config, random_container, arc)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_vessel_paths, path)


def register_itinerary(input_data: InputData, config: GenerationConfig,
                       random_container: RandomContainer, itinerary: Itinerary) -> None:
    """ Registers InputData.Itinerary to input_data.
    Will assign identifier if needed. Will check that identifier is correct on registration.
    Registers all arcs by calling register_arc if identifier is not assigned.
    Consistent when arc is already registered.

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        itinerary: Itinerary to register.
    """
    if itinerary.id_ is None:
        logging.info("register itinerary {0} called".format(len(input_data.array_itineraries)))
        arc: Arc
        for arc in itinerary.ordered_arcs:
            register_arc(input_data, config, random_container, arc)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_itineraries, itinerary)


def register_allotment_entry(
        input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer, allotment_entry: AllotmentEntry) -> None:
    """ Will assign id to the new allotment entry.
    Calls register_itinerary if id for allotment entry is not assigned.

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        allotment_entry: The allotment entry to register.
    """
    if allotment_entry.id_ is None:
        logging.info("register allotment_entry {0} called; for itinerary {1}".format(
            len(input_data.array_allotment_entries), allotment_entry.itinerary.id_))
        register_itinerary(input_data, config, random_container, allotment_entry.itinerary)
    _register_object_routine(input_data, config, random_container,
                             input_data.array_allotment_entries, allotment_entry)


def register_allotment(input_data: InputData, config: GenerationConfig,
                       random_container: RandomContainer, allotment: Allotment) -> None:
    """ Will assign id to the new allotment and add to input_data.
    Registration performs consistency check if id is already assigned.
    Calls register_allotment_entry if id is not assigned.

    Args:
        input_data: The InputData entity.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        allotment: The allotment to register.
    """
    if allotment.id_ is None:
        logging.info("register allotment {0} is called".format(len(input_data.array_allotments)))
        entry: AllotmentEntry
        for entry in allotment.entries:
            register_allotment_entry(input_data, config, random_container, entry)
    _register_object_routine(
            input_data, config, random_container, input_data.array_allotments, allotment)

# Main functions.


def fill_lease_cost(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """Fills lease cost using RV from random_container.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    rv_container: RandomContainer.EconomyRVContainer = random_container.economic_rv_container
    input_data.lease_cost = rv_container.lease_cost_rv.generate()


def compute_distance_matrix(input_data: InputData, config: GenerationConfig,
                            random_container: RandomContainer) -> None:
    """ Computes distance_matrix in input_data
    using array_point2d_geometry from input_data.
    Usual Euclidean distance is used.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    geometry_2d: List[Point2D] = input_data.array_point2d_geometry
    distance_matrix: List[List[float]] = [
        [0. for __ in range(len(geometry_2d))]
        for ___ in range(len(geometry_2d))
    ]
    first_id: int; first_point: Point2D; second_id: int; second_point: Point2D
    for first_id, first_point in enumerate(geometry_2d):
        for second_id, second_point in enumerate(geometry_2d):
            dx: float = first_point.x - second_point.x
            dy: float = first_point.y - second_point.y
            distance: float = math.sqrt(dx * dx + dy * dy)
            distance_matrix[first_id][second_id] = distance
    input_data.distance_matrix = distance_matrix


def fill_port_array(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Fills ports in input_data.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    port_id: int
    for port_id in range(config.port_config.PORT_COUNT):
        port: Port = _generate_random_port(input_data, config, random_container)
        register_port(input_data, config, random_container, port)


def fill_geography_and_coordinates(input_data: InputData, config: GenerationConfig,
                                   random_container: RandomContainer) -> None:
    """ Fills geography and coordinates in input_data for each port.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    port_config: GenerationConfig.PortGenerationConfig = config.port_config
    geometry_rv_container: RandomContainer.GeometryRVContainer
    geometry_rv_container = random_container.geometry_rv_container

    assert(port_config.GEOGRAPHY_COUNT == 2)
    input_data.geography_to_port = [list(), list()]

    first_geo_amount: int = geometry_rv_container.geography_amount_rv.generate()
    input_data.geography_to_port[0] = list(range(first_geo_amount))
    input_data.geography_to_port[1] = list(range(first_geo_amount, port_config.PORT_COUNT))

    array_coord: List[Point2D] = list()
    x_coord_generator: List[RandomVariable] = [
        geometry_rv_container.x_left_coord_rv, geometry_rv_container.x_right_coord_rv]

    port_index: int = 0; geo_type: int; index: int
    for geo_type in range(port_config.GEOGRAPHY_COUNT):
        for index in range(len(input_data.geography_to_port[geo_type])):
            array_coord.append(Point2D(x_coord_generator[geo_type].generate(),
                                       geometry_rv_container.y_coord_rv.generate()))
            input_data.array_ports[port_index].geography = geo_type
            port_index += 1

    input_data.array_point2d_geometry = array_coord


def fill_spot_geography_coefficient(input_data: InputData, config: GenerationConfig,
                                    random_container: RandomContainer) -> None:
    """ Assigns geography coefficient for spot market in input_data.
    Uses according fields in config.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    input_data.pricing_spot_geography_coefficient = config.PRICING_SPOT_GEOGRAPHY_COEFF
    input_data.capacity_spot_geography_coefficient = config.CAPACITY_SPOT_GEOGRAPHY_COEFF


def fill_allotment_geography_coefficient(input_data: InputData, config: GenerationConfig,
                                         random_container: RandomContainer) -> None:
    """ Assigns geography coefficient for allotments in input_data.
    Uses according fields in config.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    input_data.pricing_allotment_geography_coefficient = config.PRICING_LONG_GEOGRAPHY_COEFF
    input_data.capacity_allotment_geography_coefficient = config.CAPACITY_LONG_GEOGRAPHY_COEFF


def fill_vessel_data_array(input_data: InputData, config: GenerationConfig,
                           random_container: RandomContainer) -> None:
    """ Creates vessels in input_data.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    vessel_id: int
    for vessel_id in range(config.vessel_config.VESSEL_COUNT):
        vessel: VesselData = _generate_random_vessel(input_data, config, random_container)
        register_vessel(input_data, config, random_container, vessel)


def compute_vessels_in_port(input_data: InputData, config: GenerationConfig,
                            random_container: RandomContainer) -> None:
    """ Fills input_data.vessels_in_port. Assumes that
    input_data.array_vessels is built, and ways are filled.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    input_data.vessels_in_port = [set() for _ in input_data.array_ports]
    vessel: VesselData
    for vessel in input_data.array_vessels:
        way: List[int] = vessel.way
        port_id: int
        for port_id in way:
            input_data.vessels_in_port[port_id].add(vessel)


def fill_schedules(input_data: InputData, config: GenerationConfig,
                   random_container: RandomContainer) -> None:
    """ Fills schedules in Input Data in general way.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    fill_schedules_using_way_generator(
        input_data, config, random_container,
        lambda input_data_var, config_var, random_container_var,  vessel_id:
            _generate_random_way(input_data_var, config_var, random_container_var)
    )


def fill_schedules_cycles_debug(input_data: InputData, config: GenerationConfig,
                                random_container: RandomContainer, cycle_count: int) -> None:
    """ Fills schedules in Input Data, where vessel ways are cycles
    intersecting in single point.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        cycle_count: The number of circles to generate.
    """
    array_cycles: List[List[int]] = _generate_ways_for_joined_cycles(
        input_data, config, random_container, cycle_count)
    fill_schedules_using_way_generator(
        input_data, config, random_container,
        lambda input_data_var, config_var, random_container_var, vessel_id: array_cycles[vessel_id]
    )


def make_arcs_from_nodes(path_nodes: List[Node], vessel_id: int) -> List[Arc]:
    """ Makes arcs from a list of nodes, which represent a vessel path.

    Args:
        path_nodes: The nodes on a vessel path.
        vessel_id: The vessel identifier.

    Returns:
        The list with arcs, each arc is made from consecutive nodes.
    """
    prev_node: Optional[Node] = None
    arc_array: List[Arc] = list()
    node: Node
    for node in path_nodes:
        if prev_node is not None:
            arc_type: Optional[Literal[ArcType.travel, ArcType.reload, ArcType.wait]] = None
            if node.type_ is NodeType.arrival:
                arc_type = ArcType.travel
            elif node.type_ is NodeType.departure:
                arc_type = ArcType.wait
            assert prev_node.real_time < node.real_time
            arc: Arc = Arc(prev_node, node, arc_type, vessel_id)
            arc_array.append(arc)
        prev_node = node
    return arc_array


def fill_schedules_using_way_generator(
        input_data: InputData,
        config: GenerationConfig,
        random_container: RandomContainer,
        way_generator: Callable[[InputData, GenerationConfig, RandomContainer, int], List[int]]
        ) -> None:
    """ Fills schedules in input_data. Requires distance matrix, ports
    and vessels initialization in  input_data. Uses way_generator to generate vessel ways.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        way_generator: A function to generate way.
    """
    rv_container: RandomContainer.VesselRVContainer = random_container.vessel_rv_container
    distance_matrix: List[List[float]] = input_data.distance_matrix
    vessel_config: GenerationConfig.VesselGenerationConfig = config.vessel_config

    vessel_id: int
    for vessel_id in range(config.vessel_config.VESSEL_COUNT):
        way: List[int] = way_generator(input_data, config, random_container, vessel_id)
        input_data.array_vessels[vessel_id].way = way

        #  Building schedule for the initial period(s).
        path_nodes: List[Node] = list()
        previous_port: Optional[int] = None
        vessel_data: VesselData = input_data.array_vessels[vessel_id]
        initial_time: float = config.event_config.DEPARTURE_SHIFT
        passed_time: float = initial_time + rv_container.shift_rv.generate()

        index: int; current_port: int
        for index, current_port in enumerate(way):
            arrival_node: Node = Node(current_port, passed_time, NodeType.arrival)
            if previous_port is not None:
                distance: float = distance_matrix[previous_port][current_port]
                time_shipped: float = distance / vessel_data.speed_avg
                assert time_shipped > 0.
                arrival_node.real_time += time_shipped
                passed_time += time_shipped
                path_nodes.append(arrival_node)
            wait_duration: float = rv_container.wait_rv.generate()
            assert wait_duration > 0.
            passed_time += wait_duration
            depart_node: Node = Node(current_port, passed_time, NodeType.departure)
            if index + 1 != len(way):
                path_nodes.append(depart_node)
            previous_port = current_port

        # Expanding initial period until the end of time horizon.
        periods_shipped: int = math.ceil(
                (passed_time - initial_time) / config.vessel_config.SINGLE_PERIOD)
        expansion_count: int = int(config.vessel_config.FULL_TIME_PERIOD /
                              (periods_shipped * config.vessel_config.SINGLE_PERIOD))
        nodes_in_period: int = len(path_nodes)

        period_count: int; node_id: int
        for period_count in range(1, expansion_count):
            for node_id in range(nodes_in_period):
                initial_node: Node = path_nodes[node_id]
                expanded_node: Node = Node(
                    initial_node.port_id, initial_node.real_time +
                    period_count * config.vessel_config.SINGLE_PERIOD * periods_shipped,
                    initial_node.type_)
                assert expanded_node.real_time > path_nodes[-1].real_time, "Problematic schedule?"
                path_nodes.append(expanded_node)

        # Building arcs corresponding to path_nodes.
        arc_array: List[Arc] = make_arcs_from_nodes(path_nodes, vessel_id)
        path: VesselPath = VesselPath(arc_array, vessel_id)
        register_path(input_data, config, random_container, path)


def compute_node_structure(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Computes node structure of input_data.
    Builds time_sorted_nodes, arrival_nodes_to_port, departure_nodes_from_port.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    input_data.time_sorted_nodes = sorted(
        input_data.array_nodes, key=cmp_to_key(lambda f, s: f.real_time - s.real_time))
    input_data.arrival_nodes_to_port = [list() for _ in input_data.array_ports]
    input_data.departure_nodes_from_port = [list() for _ in input_data.array_ports]

    node: Node
    for node in input_data.time_sorted_nodes:
        port_id: int = node.port_id
        if node.type_ is NodeType.arrival:
            input_data.arrival_nodes_to_port[port_id].append(node)
        else:
            input_data.departure_nodes_from_port[port_id].append(node)


def compute_arc_structure(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Computes arc structure for input_data. It is assumed that input_data
    contains array_arcs, but does not contain reload arcs (i.e.
    this function launched after creating schedules, but before creating itineraries).

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    input_data.wait_arcs_from_node = [list() for __ in input_data.array_nodes]
    input_data.travel_arcs_from_node = [list() for __ in input_data.array_nodes]
    input_data.reload_arcs_from_node = [list() for __ in input_data.array_nodes]
    input_data.arcs_from_node = [list() for __ in input_data.array_nodes]

    arc: InputData.Arc
    for arc in input_data.array_arcs:
        from_node: InputData.Node = arc.from_node
        if arc.type_ is ArcType.travel:
            input_data.travel_arcs_from_node[from_node.id_].append(arc)
        elif arc.type_ is ArcType.wait:
            input_data.wait_arcs_from_node[from_node.id_].append(arc)
        else:
            raise ValueError("At this stage arc is not supposed to be of" +
                             "reload type.")


def compute_itineraries(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Computes itineraries for input_data.
    Uses looking forward on config.vessel_config.FORWARD_LOOK in real time.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    port_count: int = len(input_data.array_ports)
    vessel_config: GenerationConfig.VesselGenerationConfig = config.vessel_config

    port_stats: Optional[List[Tuple[float, Optional[Any]]]] = None
    order_index: int; initial_node: Node
    for order_index, initial_node in enumerate(input_data.time_sorted_nodes):
        # Create itineraries starting from departure node initial_node.
        if initial_node.type_ is NodeType.departure:
            port_stats = [(config.INFINITY, None) for port_id in range(port_count)]
            port_stats[initial_node.port_id] = (initial_node.real_time, None)
            next_index: int
            for next_index in range(order_index, len(input_data.time_sorted_nodes)):
                # Next node is used for relaxation below.
                # Break if too much time passed.
                next_node: Node = input_data.time_sorted_nodes[next_index]
                if next_node.real_time - initial_node.real_time > vessel_config.FORWARD_LOOK:
                    break
                # If relaxation is feasible (we have arrival to port
                # mentioned in next_node before time of next_node),
                # do relaxation with _update_port_visiting.
                if port_stats[next_node.port_id][0] <= next_node.real_time:
                    arc: Arc
                    for arc in input_data.travel_arcs_from_node[next_node.id_]:
                        _update_port_visiting(input_data, config, random_container, port_stats, arc)
            # Restore itineraries starting from initial_node to all other ports.
            _restore_itineraries(input_data, config, random_container, port_stats)


def compute_arc_costs(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Compute arc costs per TEU as sum of loading, off-loading,
    storage, lease, travelling costs. Writes all to input_data.
    Requires: arcs, ports, nodes, vessels in input_data.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    arc: Arc
    for arc in input_data.array_arcs:
        spent_time: float = arc.to_node.real_time - arc.from_node.real_time
        assert spent_time > 0., "Time in destination node is less than time in source node?"
        lease_pay: float = input_data.lease_cost * spent_time
        assert lease_pay > 0., "Negative lease pay?"
        if arc.type_ is ArcType.reload:
            port_id: int = arc.to_node.port_id
            port: Port = input_data.array_ports[port_id]
            loading_costs: float = port.off_load_cost + port.load_cost
            assert loading_costs > 0., "Negative loading costs?"
            wait_cost: float = port.storage_cost * spent_time
            assert wait_cost > 0., "Negative wait cost?"
            arc.cost = wait_cost + loading_costs + lease_pay
        elif arc.type_ is ArcType.wait:
            arc.cost = lease_pay
        elif arc.type_ is ArcType.travel:
            vessel_id: int = arc.vessel_id
            vessel_speed: float = input_data.array_vessels[vessel_id].speed_avg
            distance: float = vessel_speed * spent_time
            cost_per_mile: float = config.economic_config.COST_PER_MILE
            assert cost_per_mile > 0, "Negative cost per mile?"
            arc.cost = distance * cost_per_mile + lease_pay
        # Assume in experiment that cost for empty container is
        # the same as the cost of non-empty container.
        arc.empty_cost = arc.cost


def adjust_hiring_costs_by_geography(
        input_data: InputData, config: GenerationConfig, rv_container: RandomContainer) -> None:
    """
    Increase hiring cost so that it would be cheaper to hire and transport empty TEU,
    than to hire it in destination port. High hiring costs should
    appear only in more expensive geographies.
    The greater hiring cost is, the less off-hiring cost becomes.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    used: List[bool] = [False for __ in input_data.array_ports]
    k_adjust: float = config.port_config.HIRING_ADJUST_COEF

    arc: Arc
    for arc in input_data.array_arcs:
        from_port: Port = input_data.array_ports[arc.from_node.port_id]
        to_port: Port = input_data.array_ports[arc.to_node.port_id]
        geo_cost: List[List[float]] = input_data.pricing_allotment_geography_coefficient

        hiring_base: float = rv_container.port_rv_container.hiring_cost_rv.generate()
        offhiring_base: float = rv_container.port_rv_container.off_hiring_cost_rv.generate()

        if (geo_cost[from_port.geography][to_port.geography]
                > geo_cost[to_port.geography][from_port.geography]):
            move_cost: float = from_port.hiring_cost + arc.empty_cost
            if not used[to_port.id_]:
                to_port.hiring_cost = move_cost * k_adjust + hiring_base
            if not used[from_port.id_]:
                from_port.off_hiring_cost = move_cost * k_adjust + offhiring_base
        else:
            move_cost: float = to_port.hiring_cost + arc.empty_cost
            if not used[from_port.id_]:
                from_port.hiring_cost = move_cost * k_adjust + hiring_base
            if not used[to_port.id_]:
                to_port.off_hiring_cost = move_cost * k_adjust + offhiring_base

        used[from_port.id_] = True
        used[to_port.id_] = True


def compute_itinerary_costs(input_data: InputData, config: GenerationConfig,
                            random_container: RandomContainer) -> None:
    """ Computes cost of complete itinerary per-TEU.
    Uses data computed by compute_arc_costs.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    array_ports: List[Port] = input_data.array_ports
    power_ratio: float = config.economic_config.COST_RATIO_POWER
    itinerary: Itinerary
    for itinerary in input_data.array_itineraries:
        source_port: Port = array_ports[itinerary.ordered_arcs[0].from_node.port_id]
        destination_port: Port = array_ports[itinerary.ordered_arcs[-1].to_node.port_id]
        moving_costs: float = source_port.load_cost + destination_port.off_load_cost
        itinerary.cost = float(moving_costs)
        itinerary.empty_cost = float(moving_costs)
        arc: Arc
        for arc in itinerary.ordered_arcs:
            itinerary.cost += arc.cost
            itinerary.empty_cost += arc.empty_cost
        itinerary.cost = itinerary.cost ** power_ratio
        itinerary.empty_cost = itinerary.cost ** power_ratio


def compute_itinerary_decline_costs(input_data: InputData, config: GenerationConfig,
                                    random_container: RandomContainer) -> None:
    """ Computes decline cost for itinerary per-TEU.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    itinerary: Itinerary
    for itinerary in input_data.array_itineraries:
        itinerary.decline_cost = config.economic_config.DECLINE_COST_RATIO * itinerary.cost


def compute_itinerary_structure(input_data: InputData, config: GenerationConfig,
                                random_container: RandomContainer) -> None:
    """ Computes itineraries from arc, itineraries to arc, and
    itineraries containing arc. Writes all this to input_data.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    array_arcs: List[Arc] = input_data.array_arcs
    input_data.itineraries_from_arc = [list() for _ in range(len(array_arcs))]
    input_data.itineraries_to_arc = [list() for _ in range(len(array_arcs))]
    input_data.itineraries_containing_arc = [list() for _ in range(len(array_arcs))]

    itinerary: Itinerary
    for itinerary in input_data.array_itineraries:
        initial_arc: Arc = itinerary.ordered_arcs[0]
        input_data.itineraries_from_arc[initial_arc.id_].append(itinerary)
        final_arc: Arc = itinerary.ordered_arcs[-1]
        input_data.itineraries_to_arc[final_arc.id_].append(itinerary)
        arc: Arc
        for arc in itinerary.ordered_arcs:
            input_data.itineraries_containing_arc[arc.id_].append(itinerary)


def fill_itinerary_prepared_capacity(input_data: InputData, config: GenerationConfig,
                                     random_container: RandomContainer) -> None:
    """ Computes prepared capacity for itinerary.
    Prepared capacity is computed via _get_bottleneck_divided_capacity.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    itinerary: Itinerary
    for itinerary in input_data.array_itineraries:
        itinerary.prepared_capacity = _get_bottleneck_divided_capacity(
            input_data, config, random_container, itinerary
        )


def fill_itinerary_spot_return_price(input_data: InputData,
                                     config: GenerationConfig,
                                     random_container: RandomContainer) -> None:
    """ Computes fixed return price in case of spot market cancellation
    for each itinerary. This price is fixed and does not depend on the
    price customer paid at buying.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    economic_config: GenerationConfig.EconomicConfig = config.economic_config
    sensitivity_power: float = economic_config.SENSITIVITY_RATIO_POWER

    itinerary: Itinerary
    for itinerary in input_data.array_itineraries:
        if itinerary.prepared_capacity is None:
            itinerary.prepared_capacity = _get_bottleneck_divided_capacity(
                input_data, config, random_container, itinerary)

        source_port: Port = input_data.array_ports[itinerary.ordered_arcs[0].from_node.port_id]
        destination_port: Port = input_data.array_ports[itinerary.ordered_arcs[-1].to_node.port_id]

        k_geography: float = input_data.pricing_spot_geography_coefficient[source_port.geography][
            destination_port.geography]
        inverse_sensitivity: float = k_geography * itinerary.cost ** sensitivity_power

        k_capacity: float = input_data.capacity_spot_geography_coefficient[
            source_port.geography][destination_port.geography]
        capacity_ratio: float = (
                k_capacity * itinerary.prepared_capacity / config.event_config.PRICING_STAGES)

        basic_price: float = itinerary.cost + inverse_sensitivity * capacity_ratio
        itinerary.return_price = economic_config.SPOT_RETURN_RATIO * basic_price
        itinerary.decline_cost = max(
                itinerary.decline_cost,
                itinerary.return_price * economic_config.DECLINE_COST_RATIO,
                basic_price * economic_config.DECLINE_COST_RATIO)

def fill_itinerary_show_rv(input_data: InputData, config: GenerationConfig,
                           random_container: RandomContainer) -> None:
    """ Fills Spot Market show rates for itineraries.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    rv_container: RandomContainer.EconomyRVContainer = random_container.economic_rv_container
    itinerary: Itinerary
    for itinerary in input_data.array_itineraries:
        show_proba: float = rv_container.spot_show_ratio_generator_rv.generate()
        itinerary.show_rv_func = ShowRate(show_proba)


def _get_bottleneck_divided_capacity(
        input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer, itinerary: Itinerary) -> float:
    """ Computes bottleneck divided capacity --- minimal arc capacity
    divided on the number of itineraries using that arc, among all
    arcs of itinerary.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        itinerary: Itinerary to process.

    Returns:
        The computed capacity fraction.
    """
    bottleneck_capacity: float = config.INFINITY
    arc: InputData.Arc
    for arc in itinerary.ordered_arcs:
        if arc.vessel_id is not None:  # Only travel arcs are considered.
            vessel: VesselData = input_data.array_vessels[arc.vessel_id]
            using_cnt: int = len(input_data.itineraries_containing_arc[arc.id_])
            average_capacity: float = vessel.capacity / using_cnt
            bottleneck_capacity = min(bottleneck_capacity, average_capacity)
    return bottleneck_capacity


def fill_allotment_entries(input_data: InputData, config: GenerationConfig,
                           random_container: RandomContainer) -> None:
    """ Creates allotment entries and writes them to input_data.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    rv_container: RandomContainer.EconomyRVContainer = random_container.economic_rv_container
    sensitivity_power: float = config.economic_config.SENSITIVITY_RATIO_POWER
    itinerary: Itinerary
    for itinerary in input_data.array_itineraries:
        # Amount of allotment entries for itinerary.
        count: int = rv_container.allotment_entry_count_rv.generate()
        # Considered capacity.
        if count > 0:
            # Prepare values for allotment entry generation.
            source_port: Port = input_data.array_ports[itinerary.ordered_arcs[0].from_node.port_id]
            destination_port: Port = input_data.array_ports[
                    itinerary.ordered_arcs[0].to_node.port_id]
            k_geography_pricing: float = input_data.pricing_allotment_geography_coefficient[
                source_port.geography][destination_port.geography]
            k_geography_capacity: float = input_data.capacity_allotment_geography_coefficient[
                source_port.geography][destination_port.geography]
            capacity_to_use: int = int(k_geography_capacity * itinerary.prepared_capacity + 1)
            inverse_sensitivity: float = k_geography_pricing * itinerary.cost ** sensitivity_power
            capacity_per_entry: int = int(capacity_to_use / count + 1)
            basic_price: float = itinerary.cost + inverse_sensitivity * capacity_per_entry
            demand: Optional[AbstractDemand] = None
            if config.LONG_DEMAND_TYPE is DemandType.exponential:
                demand = demand_factory_method(
                    DemandType.exponential,
                    capacity_per_entry * math.exp(basic_price / (basic_price - itinerary.cost)),
                    1. / (basic_price - itinerary.cost)
                )
                max_scale: float = 1e6
                demand.scale = min(demand.scale, max_scale)
            elif config.LONG_DEMAND_TYPE is DemandType.linear:
                demand = demand_factory_method(
                    DemandType.linear,
                    capacity_per_entry * (2 + itinerary.cost / (basic_price - itinerary.cost)),
                    - capacity_per_entry / (basic_price - itinerary.cost)
                )
                max_additive: float = 1e6
                demand.additive = min(demand.additive, max_additive)
            itinerary.decline_cost = max(itinerary.decline_cost,
                                         basic_price * config.economic_config.DECLINE_COST_RATIO)
            # Generating allotment entries.
            idx: int
            for idx in range(count):
                allotment_entry: AllotmentEntry = AllotmentEntry()
                final_price: float = (
                        basic_price + rv_container.allotment_price_fluctuation_rv.generate())
                allotment_entry.price = final_price
                cancel_return: float = final_price * config.economic_config.LONG_RETURN_RATIO
                cancellation_price: float = final_price - cancel_return
                assert cancellation_price >= 0
                allotment_entry.cancellation_price = cancellation_price
                allotment_entry.itinerary = itinerary
                allotment_entry.product_amount = demand.get_rv(final_price).generate()
                show_proba: float = rv_container.long_show_ratio_generator_rv.generate()
                show_rate: ShowRate = ShowRate(show_proba)
                allotment_entry.show_rv = show_rate.get_show_rv(allotment_entry.product_amount)
                register_allotment_entry(input_data, config, random_container, allotment_entry)
                itinerary.decline_cost = max(
                        itinerary.decline_cost,
                        final_price * config.economic_config.DECLINE_COST_RATIO,
                        cancel_return * config.economic_config.DECLINE_COST_RATIO,
                        cancellation_price * config.economic_config.DECLINE_COST_RATIO)


def compute_allotment_entries_from_arc(input_data: InputData,
                                       config: GenerationConfig,
                                       random_container: RandomContainer) -> None:
    """ Computes allotment entries starting from arc, for each arc in
    input_data. Writes result to input_data.allotment_entries_from_arc.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    input_data.allotment_entries_from_arc = [list() for _ in input_data.array_arcs]
    allotment_entry: AllotmentEntry
    for allotment_entry in input_data.array_allotment_entries:
        starting_arc: Arc = allotment_entry.itinerary.ordered_arcs[0]
        input_data.allotment_entries_from_arc[starting_arc.id_].append(allotment_entry)


def compute_allotment_entries_containing_arc(input_data: InputData, config: GenerationConfig,
                                             random_container: RandomContainer) -> None:
    """ Computes allotment entries containing arc, for each arc in
    input_data. Writes result to input_data.allotment_entries_containing_arc.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    input_data.allotment_entries_containing_arc = [list() for _ in input_data.array_arcs]
    allotment_entry: AllotmentEntry
    for allotment_entry in input_data.array_allotment_entries:
        itinerary: Itinerary = allotment_entry.itinerary
        arc: Arc
        for arc in itinerary.ordered_arcs:
            input_data.allotment_entries_containing_arc[arc.id_].append(allotment_entry)


def compute_allotment_entries_for_itinerary(input_data: InputData, config: GenerationConfig,
                                            random_container: RandomContainer) -> None:
    """ Computes allotment entries for itineraries in input_data.
    Writes result to input_data.allotment_entries_for_itinerary.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    input_data.allotment_entries_for_itinerary = [list() for _ in input_data.array_itineraries]
    allotment_entry: AllotmentEntry
    for allotment_entry in input_data.array_allotment_entries:
        itinerary: Itinerary = allotment_entry.itinerary
        input_data.allotment_entries_for_itinerary[itinerary.id_].append(allotment_entry)


def fill_allotments(input_data: InputData, config: GenerationConfig,
                    random_container: RandomContainer) -> None:
    """ Forms allotments based on input_data.array_allotment_entries.
    Registers them to input_data.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    item: AllotmentEntry
    entries_to_use = [item for item in input_data.array_allotment_entries]
    np.random.shuffle(entries_to_use)
    economic_rv_container: RandomContainer.EconomyRVContainer
    economic_rv_container = random_container.economic_rv_container

    while len(entries_to_use) > 0:  # Everything should go to some allotment.
        allotment_size: int = economic_rv_container.allotment_size_rv.generate()
        allotment: Allotment = Allotment()
        # Ids already in allotment.
        itinerary_ids: Set[int] = set()
        # Stop when used all, or itinerary repeated, or allotment length reached.
        while (len(entries_to_use) > 0 and entries_to_use[-1].itinerary.id_
                not in itinerary_ids and len(allotment.entries) < allotment_size):
            entry: AllotmentEntry = entries_to_use.pop()
            itinerary_ids.add(entry.itinerary.id_)
            allotment.add_entry(entry)
        register_allotment(input_data, config, random_container, allotment)


def compute_groups(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Computes groups of allotments, such that only one allotment
    from group can be selected.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    allotment_ids: List[int] = list(range(len(input_data.array_allotments)))
    np.random.shuffle(allotment_ids)
    economic_rv_container: RandomContainer.EconomyRVContainer
    economic_rv_container = random_container.economic_rv_container
    input_data.select_one_groups = list()
    while len(allotment_ids) > 0:
        group_size: int = economic_rv_container.group_size_rv.generate()
        group_size: int = min(group_size, len(allotment_ids))
        group_allotment_ids: List[int] = list()
        idx: int
        for idx in range(group_size):
            group_allotment_ids.append(allotment_ids.pop())
        input_data.select_one_groups.append(group_allotment_ids)


def compute_events(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Computes events and writes them to input_data.
        Event types are mentioned in InputData.EventType.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    event_config: GenerationConfig.EventConfig = config.event_config

    # Here pricing_stages[price_day] reflects
    # itineraries that are priced since price_day
    # until cut-off.
    pricing_events: List[Optional[Event]] = list()
    pricing_stages: List[List[Itinerary]] = list()
    if config.USE_PRICING_STAGES:
        pricing_events = [None for _ in range(event_config.TIME_MAX + 1)]
    else:
        pricing_stages = [list() for _ in range(event_config.TIME_MAX + 1)]

    current_events: List[Event] = list()
    itineraries_from_arc: List[List[Itinerary]] = input_data.itineraries_from_arc
    itineraries_to_arc: List[List[Itinerary]] = input_data.itineraries_to_arc

    single_day: int = 1
    arc: Arc
    for arc in input_data.array_arcs:

        # Arrival and cut-off. Pricing will be processed
        # later, pre-processing for pricing is done with pricing_stages.
        if arc.type_ is ArcType.travel:
            if len(itineraries_to_arc[arc.id_]) > 0:
                event_arrival: Event = _compute_event_arrival(
                        input_data, config, random_container, arc)
                current_events.append(event_arrival)
            if len(itineraries_from_arc[arc.id_]) > 0:
                event_cut_off: Event = _compute_event_cutoff(
                        input_data, config, random_container, arc)
                current_events.append(event_cut_off)

                # Do pre-processing for pricing. Write ids of itineraries
                # to be priced into related places of pricing_stages.
                cut_off_next_day: int = int(single_day + event_cut_off.real_time)
                pricing_shift: int = event_config.START_PRICING_SHIFT
                stages_count: int = event_config.PRICING_STAGES
                price_move: int = max(single_day, int(pricing_shift / stages_count))

                index_stage: int
                for index_stage in range(stages_count):
                    shift_stage: int = price_move * (index_stage + 1)
                    pricing_time: int = cut_off_next_day - shift_stage

                    assert pricing_time <= event_config.TIME_MAX + 1, f"pricing_time > TIME_MAX + 1"
                    assert pricing_time >= 0, f"pricing_time = {pricing_time} < 0"

                    if config.USE_PRICING_STAGES:  # Update pricing events.
                        if pricing_events[pricing_time] is None:
                            pricing_events[pricing_time] = Event(
                                EventType.pricing, pricing_time, related_itinerary_ids=list())
                            pricing_events[pricing_time].duration = 0.0
                        entry: Itinerary
                        pricing_events[pricing_time].related_itinerary_ids += [
                            entry.id_ for entry in itineraries_from_arc[arc.id_]]
                        pricing_events[pricing_time].pricing_durations += [
                            price_move] * len(itineraries_from_arc[arc.id_])
                    else:   # Update pricing stages.
                        pricing_stages[pricing_time] += itineraries_from_arc[arc.id_]

    if config.USE_PRICING_STAGES:
        element: Event
        current_events += [element for element in pricing_events if element]

    # Array current_events required to be sorted by time for
    # function _perform_pricing_merge.
    final_events: List[Event] = list()
    current_events.sort(key=lambda this_event: this_event.real_time)
    if config.USE_PRICING_STAGES:
        final_events = current_events
    else:
        final_events = _perform_pricing_merge(
            input_data, config, random_container, current_events, pricing_stages)

    # Assign relative times.
    index: int; event: Event
    for index, event in enumerate(final_events):
        event.relative_time = index

    input_data.array_events = final_events


def compute_pricing_event_durations(input_data: InputData, config: GenerationConfig,
                                    random_container: RandomContainer) -> None:
    """ Computes durations for pricing events.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    last_pricing_time: float = float(config.event_config.TIME_MAX)
    event: Event
    for event in reversed(input_data.array_events):
        if event.type_ is EventType.pricing:
            event.duration = last_pricing_time - event.real_time
            last_pricing_time = event.real_time


def fill_spot_market_demand(input_data: InputData, config: GenerationConfig,
                            random_container: RandomContainer) -> None:
    """ Fills spot market demand for each event for each itinerary.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
    """
    # Prepare short names.
    economic_config: GenerationConfig.EconomicConfig = config.economic_config
    sensitivity_power: float = economic_config.SENSITIVITY_RATIO_POWER

    # Compute pricing durations for each itinerary.
    itinerary_pricing_durations: List[float] = [0.0 for _ in input_data.array_itineraries]
    event: Event
    for event in input_data.array_events:
        if event.type_ is EventType.pricing:
            ind: int; id_itinerary: int
            for ind, id_itinerary in enumerate(event.related_itinerary_ids):
                if config.USE_PRICING_STAGES:
                    itinerary_pricing_durations[id_itinerary] += event.pricing_durations[ind]
                else:
                    itinerary_pricing_durations[id_itinerary] += event.duration

    # Now assign spot demand for each itinerary for each event.
    event: Event
    for event in input_data.array_events:
        event.demands = list()
        if event.type_ is EventType.pricing:
            ind: int; id_itinerary: int
            for ind, id_itinerary in enumerate(event.related_itinerary_ids):
                itinerary: Itinerary = input_data.array_itineraries[id_itinerary]
                pricing_duration: float = itinerary_pricing_durations[id_itinerary]
                source_port: Port = input_data.array_ports[
                        itinerary.ordered_arcs[0].from_node.port_id]
                destination_port: Port = input_data.array_ports[
                        itinerary.ordered_arcs[0].to_node.port_id]
                # Capacity shipped by event is proportional to event duration.
                k_geography_capacity: float = input_data.capacity_spot_geography_coefficient[
                        source_port.geography][destination_port.geography]

                capacity_for_event: Optional[int] = None
                if config.USE_PRICING_STAGES:
                    capacity_for_event = int(itinerary.prepared_capacity * k_geography_capacity
                                         * event.pricing_durations[ind] / pricing_duration + 1)
                else:
                    capacity_for_event = int(itinerary.prepared_capacity * k_geography_capacity
                                         * event.duration / pricing_duration + 1)

                k_geography_pricing: float = input_data.pricing_spot_geography_coefficient[
                        source_port.geography][destination_port.geography]
                inverse_sensitivity: float = (
                        k_geography_pricing * itinerary.cost ** sensitivity_power)
                basic_cost: float = itinerary.cost
                basic_price: float = basic_cost + capacity_for_event * inverse_sensitivity

                if config.SPOT_DEMAND_TYPE is DemandType.exponential:
                    event.demands.append(demand_factory_method(
                        DemandType.exponential,
                        capacity_for_event * math.exp(basic_price / (basic_price - basic_cost)),
                        1. / (basic_price - basic_cost)))
                    max_scale: float = 1e6
                    event.demands[-1].scale = min(event.demands[-1].scale, max_scale)


                elif config.SPOT_DEMAND_TYPE is DemandType.linear:
                    event.demands.append(demand_factory_method(
                        DemandType.linear,
                        capacity_for_event * (2. + basic_cost/  (basic_price - basic_cost)),
                        - capacity_for_event / (basic_price - basic_cost)))
                    max_additive: float = 1e6
                    event.demands[-1].additive = min(event.demands[-1].additive, max_additive)


def apply_demand_drift(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Applies demand drift to make demand non-stationary.
    The drift is retrieved from random container and
    is applied either to additive component for linear demand,
    or to scale component for exponential demand.

    Args:
        input_data: The InputData structure to update.
        config: Configuration for data generation.
        random_container: Container with precomputed randomness.
    """
    event: Event
    for event in input_data.array_events:
        if event.type_ is EventType.pricing:
            drift_container: RandomContainer.NonstationaryContainer
            drift_container = random_container.nonstationary_rv_container
            drift_coeff: float = drift_container.get_coefficient(event.real_time)
            demand: AbstractDemand
            for demand in event.demands:
                if demand.type_ is DemandType.linear:
                    demand: LinearDemand
                    demand.additive *= drift_coeff
                elif demand.type_ is DemandType.exponential:
                    demand: ExponentialDemand
                    demand.scale *= drift_coeff
                else:
                    raise ValueError("Unknown Demand Type!")


# Service functions.


def _generate_random_port(input_data: InputData, config: GenerationConfig,
                          random_container: RandomContainer) -> Port:
    """ Generates random port based on information given in random_container.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.

    Returns:
        Generated Port.
    """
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


def _generate_random_vessel(input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer) -> VesselData:
    """ Generates random VesselData with way = None
    (assumed to be filled later, e.g. in fill_schedules). Initializes speed and capacity.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.

    Returns:
        Generated VesselData.
    """
    vessel_data: VesselData = VesselData()
    rv_container: RandomContainer.VesselRVContainer = random_container.vessel_rv_container
    vessel_data.capacity = rv_container.teu_rv.generate()
    vessel_data.speed_avg = rv_container.speed_rv.generate()
    return vessel_data


def _generate_ways_for_joined_cycles(input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer, cycle_count: int) -> List[List[int]]:
    """ Creates cycle_count cycles intersecting in one port.
    Returns array containing these cycles.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.
        cycle_count: The number of circular cycles to intersect in one port.

    Returns:
        The generated ways.
    """
    geo_port_array: List[Tuple[int, int]] = list()
    geo_type: int; port: int
    for geo_type in range(config.port_config.GEOGRAPHY_COUNT):
        for port in input_data.geography_to_port[geo_type]:
            geo_port_array.append((geo_type, port))
    geo_port_array.sort()
    geo_port_array.reverse()
    common_port_pair: Tuple[int, int] = geo_port_array.pop()
    assert_message: str = f"geo_array_len = {len(geo_port_array)} < cycle_count = {cycle_count}"
    assert len(geo_port_array) >= cycle_count, assert_message
    ways: List[List[Tuple[int, int]]] = [[common_port_pair] for _ in range(cycle_count)]
    np.random.shuffle(geo_port_array)

    index: int = 0
    port_pair: Tuple[int, int]
    for port_pair in geo_port_array:
        index %= cycle_count
        ways[index].append(port_pair)
        index += 1

    ways_ports: List[List[int]] = [list() for _ in range(cycle_count)]
    index: int; idx: int
    for index in range(cycle_count):
        ways[index].sort()
        ways_ports[index] = [ways[index][idx][1] for idx in range(len(ways[index]))]

    index: int
    for index in range(cycle_count, config.vessel_config.VESSEL_COUNT):
        ways_ports.append(list(ways_ports[index % cycle_count]))

    return ways_ports


def _generate_random_way(input_data: InputData, config: GenerationConfig,
                         random_container: RandomContainer) -> List[int]:
    """ Creates and returns single random way going between two geographies.

    Args:
        input_data: The InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed randomness.

    Returns:
         The created way.
    """
    geography_g1: int = np.random.choice(input_data.geography_to_port[0])
    geography_g2: int = np.random.choice(input_data.geography_to_port[1])
    geography_g3: int = np.random.choice(input_data.geography_to_port[1])
    geography_g4: int = np.random.choice(input_data.geography_to_port[0])
    vessel_rv_container: RandomContainer.VesselRVContainer = random_container.vessel_rv_container
    geo_0_len: int = vessel_rv_container.way_len_rv.generate()
    geo_1_len: int = vessel_rv_container.way_len_rv.generate()
    way_append: List[List[int]] = [
            [geography_g1, geography_g2],
            [geography_g3, geography_g4]
    ]
    way: List[int] = list()
    geo_len: List[int] = [geo_0_len, geo_1_len]

    geo_type: int
    for geo_type in range(config.port_config.GEOGRAPHY_COUNT):
        ind: int
        for ind in range(geo_len[geo_type]):
            next_port: int = np.random.choice(input_data.geography_to_port[geo_type])
            if len(way) == 0 or next_port != way[-1]:
                way.append(next_port)
        next_port: int
        for next_port in way_append[geo_type]:
            if len(way) == 0 or next_port != way[-1]:
                way.append(next_port)
    return way


def _update_port_visiting(
        input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer, port_stats: List[Tuple[float, Arc]], arc: Arc) -> None:
    """ Performs relaxation for compute_itineraries in port_stats by arc.

    Args:
        input_data: InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed Randomness.
        port_stats: Structure mapping destination port into arrival real time and corresponding arc.
        arc: Pivoting arc to derive destination port.
    """
    destination_node: Node = arc.to_node
    assert(arc.to_node.type_ is NodeType.arrival)
    id_destination_port: int = arc.to_node.port_id
    prev_value: Tuple[float, Arc] = port_stats[id_destination_port]
    this_value: Tuple[float, Arc] = (destination_node.real_time, arc)
    if this_value[0] < prev_value[0]:
        port_stats[id_destination_port] = this_value


def _restore_itineraries(input_data: InputData,
                         config: GenerationConfig,
                         random_container: RandomContainer,
                         raw_port_stats: List[Tuple[float, Arc]]) -> None:
    """ Restores itineraries from port_stats built in compute_itineraries.

    Args:
        input_data: InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed Randomness.
        raw_port_stats: Auxiliary structure. Format of port_stats: length = amount of ports,
            each entry represents data related to port.
            This data consists of two fields: (time, arc).
            Time is the least possible time to reach the port.
            And arc represents the way this port was reached.
    """

    port_config: GenerationConfig.PortGenerationConfig = config.port_config
    # Add index to tuple to store initial index (representing port) after sorting.
    port_stats: List[Optional[Tuple[float, Arc, int]]] = [None for _ in raw_port_stats]

    index: int; stats: Tuple[float, Arc]
    for index, stats in enumerate(raw_port_stats):
        port_stats[index] = (stats[0], stats[1], index)

    time_sorted_stats: List[Tuple[float, Arc, int]] = sorted(
            port_stats, key=lambda this_entry: this_entry[0])

    # We will restore itineraries in the increasing order of time to reach destination.
    # Suppose that last arc a goes from port p to port q. If itinerary for port p is already
    # built, we can just append the arc to it and get itinerary for port q.
    # If we consider ports in the increasing order of their reaching times, we can
    # use this property.
    arcs_itinerary_way: List[Optional[List[Arc]]] = [None for _ in range(len(port_stats))]
    entry: Tuple[float, Arc, int]
    for entry in time_sorted_stats:
        time: float; arc: Arc; id_port: int
        time, arc, id_port = entry
        assert(arc is None or arc.type_ is ArcType.travel)
        if arc is None and time != config.INFINITY:
            arcs_itinerary_way[id_port] = list()
        elif arc is not None:
            id_departure_port: int = arc.from_node.port_id
            arcs_itinerary_way[id_port] = list(arcs_itinerary_way[id_departure_port])
            prev_state: Tuple[float, Arc, int] = port_stats[id_departure_port]
            prev_arc: Arc = prev_state[1]
            if prev_arc is not None:
                # Then append wait or reloading arc to the end of
                # arcs_itinerary_way[id_port]. This is required, becase
                # arc is of travel type.
                reload_from: Node = prev_arc.to_node
                reload_to: Node = arc.from_node
                # Used for trying to find wait arc from
                # node reload_from to node reload_to.
                waiting_end_nodes: List[Node] = [
                    out_arc.to_node for out_arc in
                    input_data.wait_arcs_from_node[reload_from.id_]
                ]
                if reload_to not in waiting_end_nodes:
                    # Create reload arc.
                    reload_arc: Arc = Arc(reload_from, reload_to, ArcType.reload)
                    arcs_itinerary_way[id_port].append(reload_arc)
                else:
                    # Use found wait arc.
                    arcs_itinerary_way[id_port].append(
                        input_data.wait_arcs_from_node[reload_from.id_][0]
                    )
            # Append last arc and create itinerary.
            arcs_itinerary_way[id_port].append(arc)
            itinerary: Itinerary = Itinerary()
            itinerary.ordered_arcs = arcs_itinerary_way[id_port]
            if random_container.economic_rv_container.store_itinerary_rv.generate() != 0:
                register_itinerary(input_data, config, random_container, itinerary)


def _compute_event_arrival(input_data: InputData, config: GenerationConfig,
                           random_container: RandomContainer, arc: Arc) -> Event:
    """ Creates arrival event based on arc of type ArcType.travel.

    Args:
        input_data: InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed Randomness.
        arc: Funding arc.

    Returns:
        Created cutoff event.
    """
    time_arrival: float = arc.to_node.real_time
    itinerary: Itinerary
    event_arrival: Event = Event(
        EventType.arrival, time_arrival, arc, arc.to_node,
        related_itinerary_ids=[
            itinerary.id_ for itinerary in input_data.itineraries_to_arc[arc.id_]])
    event_arrival.duration = 0.
    return event_arrival


def _compute_event_cutoff(input_data: InputData, config: GenerationConfig,
                          random_container: RandomContainer, arc: Arc) -> Event:
    """ Creates cut-off event based on arc of type ArcType.travel.

    Args:
        input_data: InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed Randomness.

    Returns:
        Created cutoff event.
    """
    event_config: GenerationConfig.EventConfig = config.event_config
    time_departure: float = arc.from_node.real_time
    time_cut_off: float = time_departure - event_config.CUTOFF_SHIFT
    event_cut_off: Event = Event(
        EventType.cutoff, time_cut_off, arc, arc.from_node,
        related_itinerary_ids=[
            itinerary.id_ for itinerary in input_data.itineraries_from_arc[arc.id_]])
    event_cut_off.duration = time_departure - time_cut_off
    return event_cut_off


class TargetType(Enum):
    """ Enumeration to distinguish between event-based processing and itinerary-based processing
     in the function _perform_pricing_merge. """
    event: str = 'TargetType.event'
    stage: str = 'TargetType.stage'


def _perform_pricing_merge(
        input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer, current_events: List[Event],
        pricing_stages: List[List[Itinerary]]) -> List[Event]:
    """
    Performs adding pricing events based on other events and pricing
    stages. Special parameters: current_events -- events without pricing events.
    Expected to be sorted by real time.
    Pricing stages (pricing_stages) -- list mapping (day) -> (itineraries to price).

    Args:
        input_data: InputData entity to fill.
        config: Configuration for Data Generation.
        random_container: Container with precomputed Randomness.
        current_events: The list that contains all events except pricing events.
        pricing_stages: The list with pricing stages.

    Returns:
        List of sorted by real time events.
    """
    itineraries_on: Set[int] = set()
    final_events: List[Event] = list()
    index_current_events: int = 0
    index_pricing_stage: int = 0
    last_pricing_index: Optional[int] = None
    while index_current_events < len(current_events) or index_pricing_stage < len(pricing_stages):
        # If no pricing happens on day index_pricing_stage, go to the next day.
        while (index_pricing_stage < len(pricing_stages)
                and len(pricing_stages[index_pricing_stage]) == 0):
            index_pricing_stage += 1
        # Select which of events is earlier: next pricing or event
        # in current_events.
        candidates_to_process: List[
                Tuple[float, TargetType, Union[Event, List[Itinerary]]]] = list()
        if index_current_events < len(current_events):
            event_next: Event = current_events[index_current_events]
            time_next: float = event_next.real_time
            candidates_to_process.append((time_next, TargetType.event, event_next))
        if index_pricing_stage < len(pricing_stages):
            itinerary_list: List[Itinerary] = pricing_stages[index_pricing_stage]
            time_next: float = index_pricing_stage
            candidates_to_process.append((time_next, TargetType.stage, itinerary_list))
        candidates_to_process.sort(key=lambda entry: entry[0])
        if len(candidates_to_process) == 0:
            continue

        # Depending on which event appears earlier,
        # add related events to final_events.
        state_now: Tuple[
                float, TargetType, Union[Event, List[Itinerary]]] = candidates_to_process[0]
        if state_now[1] is TargetType.event:
            time_next: float; event_type: TargetType; event_next: Event
            time_next, event_type, event_next = state_now
            # In case of cut-off pricing for some itineraries stops.
            # Therefore, we create pricing event on the rest itineraries.
            if event_next.type_ is EventType.cutoff:
                itineraries_on: Set[int] = itineraries_on.difference(
                        set(event_next.related_itinerary_ids))
                pricing_cutoff: int = math.floor(time_next)
                if len(itineraries_on) > 0:
                    pricing_event: Event = Event(
                        EventType.pricing, pricing_cutoff,
                        related_itinerary_ids=list(itineraries_on))
                    pricing_event.real_time = pricing_cutoff
                    if last_pricing_index is not None:
                        last_pricing_event: Event = final_events[last_pricing_index]
                        last_time: float = last_pricing_event.real_time
                        if last_time == pricing_cutoff:
                            final_events[last_pricing_index] = pricing_event
                        else:
                            last_pricing_index: int = len(final_events)
                            final_events.append(pricing_event)
            # Process current event.
            final_events.append(event_next)
            index_current_events += 1

        elif state_now[1] is TargetType.stage:
            # Create pricing event on current and new itineraries.
            # Then add it to final_events.
            itinerary: Itinerary
            itinerary_set: Set[int] = set(itinerary.id_ for itinerary in state_now[2])
            itineraries_on: Set[int] = itineraries_on.union(itinerary_set)
            pricing_event: Event = Event(
                    EventType.pricing, state_now[0], related_itinerary_ids=list(itineraries_on))
            last_pricing_index: int = len(final_events)
            final_events.append(pricing_event)
            index_pricing_stage += 1
    final_events.sort(key=lambda event: event.real_time)
    return final_events

