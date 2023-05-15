""" Specifies Input Data - the structure containing input information for building policy, alongside with the
intermediate helpful data structures. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from __future__ import annotations

from typing import Optional
from typing import Any
from typing import Literal
from typing import List
from typing import Type
from typing import Set

from enum import Enum
from demand import AbstractDemand
from show_rate import ShowRate


class InputData:
    """ Data to get given to a policy. Contains information about ports, vessels, vessel paths, schedules, itineraries,
    temporal dynamics, allotments, demands and show rates.

    Attributes:
        array_ports: List of all dataset ports.
        array_vessels: List with all dataset vessels.
        array_nodes: List with all dataset nodes.
        array_arcs: List with all dataset arcs.

        array_allotment_entries: List with all dataset allotment entries.
        array_allotments: List with all dataset allotments.
        select_one_groups: List with groups, each containing several allotment ids. Only one allotment is
            supposed to get selected from each group.

        array_itineraries: List with all dataset itineraries.
        array_events: List with all dataset events.
        lease_cost: The fields for the lease cost, once generated.

        pricing_allotment_geography_coefficient: Matrix that maps [src geography][dst geography]
            into allotment pricing coefficient.
        capacity_allotment_geography_coefficient: Matrix that maps [src geography][dst geography]
            into allotment capacity coefficient.
        pricing_spot_geography_coefficient: Matrix that maps [src geography][dst geography]
            into spot pricing coefficient.
        capacity_spot_geography_coefficient: Matrix that maps [src geography][dst geography]
            into spot capacity coefficient.
        geography_to_port: List that maps geography index into a list with corresponding port indices (each
            having corresponding geography).
        array_point2d_geometry: List that maps port index into coordinates.
        distance_matrix: Matrix that maps [src port id][dst port id] into the distance between ports.
        vessels_in_port: Maps port index into a set with relevant vessel data (corresponding to vessels in the port).
        arrival_nodes_to_port: Maps port index into a list with nodes that are arrival nodes into that port.
        departure_nodes_from_port: Maps port index into a list with nodes that are departure nodes from that port.
        time_sorted_nodes: List with time-sorted nodes.
        arcs_from_node: List that maps node index into all arcs from that node.
        array_vessel_paths: List with all vessel paths in the dataset.
        wait_arcs_from_node: List that maps each node index into a list with waiting arcs from that node.
        travel_arcs_from_node: List that maps each node index into a list with travel arcs from that node.
        reload_arcs_from_node: List that maps each node index into a list with reload arcs from that node.
        itineraries_from_arc: List that maps arc index into a list with itineraries starting from that arc.
        itineraries_containing_arc: List that maps arc index into a list with itineraries that contain that arc.
        itineraries_to_arc: List that maps arc index into a list with itineraries that finish with that arc.
        allotment_entries_from_arc: List that maps arc index into a list with allotment entries starting from that arc.
        allotment_entries_containing_arc: List that maps arc index into a list
            with allotment entries containing that arc.
        allotment_entries_for_itinerary: List that maps itinerary index into a list with allotment entries pricing
            that itinerary.
    """

    class Point2D:
        """ Coordinate of point in 2D. Can be used for computing distances for completely artificial data.

        Attributes:
            x: X-axis coordinate
            y: Y-axis coordinate
        """

        def __init__(self, x: float=0., y: float=0.):
            """ Initializes Point2D.

            Args:
                x: X-axis coordinate.
                y: Y-axis coordinate
            """
            self.x: float = x
            self.y: float = y

    class Port:
        """ Entity representing port.

        Attributes:
            id_: Port identifier.
            hiring_cost: The cost to hire one TEU in the port.
            off_hiring_cost: The cost to off-hire one TEU in the port.
            load_cost: The cost to load one TEU in the port.
            off_load_cost: The cost to off-load one TEU in the port.
            storage_cost: The cost to store one TEU per one day in the port.
            initial_container_count: The starting container count stored in the port.
            geography: The index of the port geography.
            final_container_count: The final container count to remain stored in the port.
            name: The name of the port (Optional). Only relevant for the Maersk-mined data.
        """
        def __init__(self) -> None:
            """  Initializes port values to None."""
            self.id_: Optional[int] = None
            self.hiring_cost: Optional[float] = None
            self.off_hiring_cost: Optional[float] = None
            self.load_cost: Optional[float] = None
            self.off_load_cost: Optional[float] = None
            self.storage_cost: Optional[float] = None
            self.initial_container_count: Optional[int] = None
            self.geography: Optional[int] = None
            self.final_container_count: Optional[int] = None
            self.name: Optional[str] = None

        def __str__(self) -> str:
            """ Exports some of the fields describing the port to a string.

            Returns:
                The corresponding string.
            """
            return (("Port: id = {0} hiring_cost = {1}  off_hiring_cost = {2} "
                     "load_cost = {3} off_load_cost = {4} storage_cost = {5} "
                     "initial_container_count = {6} geography = {7} "
                     "final_container_count = {8}").format(
                self.id_, self.hiring_cost, self.off_hiring_cost, self.load_cost,
                self.off_load_cost, self.storage_cost, self.initial_container_count,
                self.geography, self.final_container_count))

        def __repr__(self) -> str:
            """ Exports some of the fields describing the port to a string.

            Returns:
                The corresponding string.
            """
            return self.__str__()

    class NodeType(Enum):
        """ Enumerates Node Types.

        Attributes:
            arrival: Arrival node.
            departure: Departure node.
        """
        arrival: str = 'NodeType.arrival'
        departure: str = 'NodeType.departure'

    class Node:
        """ Represents a pair of (port, time).

        Attributes:
            id_: Node identifier.
            port_id: Corresponding port identifier.
            real_time: Corresponding real time .
            type_: Corresponding Node type.
        """

        def __init__(self, port_id: Optional[int], real_time: Optional[float],
                     type_: Literal[InputData.NodeType.arrival, InputData.NodeType.departure],
                     id_: Optional[int] = None) -> None:
            """ Initializes Node fields.

            Args:
                port_id: Corresponding port identifier.
                real_time: Corresponding real time.
                type_: Type of Node (arrival or departure).
                id_: Node identifier.
            """
            self.id_: Optional[int] = id_
            self.port_id: Optional[int] = port_id
            self.real_time: Optional[float] = real_time
            self.type_: Literal[InputData.NodeType.arrival, InputData.NodeType.departure] = type_

        def __str__(self) -> str:
            """ Creates export into string of several node attributes.

            Returns:
                The created string.
            """
            return ("Node: id = {0} port_id = {1} real_time = {2}  "
                    "type = {3}").format(self.id_, self.port_id, self.real_time, self.type_)

        def __repr__(self) -> str:
            """ Creates export into string of several node attributes.

            Returns:
                The created string.
            """
            return self.__str__()

    class VesselData:
        """ Represents properties of vessel: capacity, speed, sequence of ports to repeat.

        Attributes:
            id_: Vessel identifier.
            capacity: Vessel capacity in TEU.
            speed_avg: Average vessel velocity.
            way:  Way is a sequence of port ids that vessels travels through.
        """

        def __init__(self) -> None:
            """ Initializes VesselData. """
            self.id_: Optional[int] = None
            self.capacity: Optional[int] = None
            self.speed_avg: Optional[float] = None
            self.way: Optional[List[int]] = None

        def __str__(self) -> str:
            """ Creates export into string with several attributes.

            Returns:
                The created export string.
            """
            text_fields: str = "VesselData: id = {0} capacity = {1} speed_avg = {2} way_len = {3}\n".format(
                self.id_, self.capacity, self.speed_avg, len(self.way)
            )
            text_way: str = " ".join(map(str, self.way))
            return text_fields + "way = " + text_way

        def __repr__(self) -> str:
            """ Creates export into string with several attributes.

            Returns:
                The created export string.
            """
            return self.__str__()

    class ArcType(Enum):
        """ Enumeration for Arc Types.

        Attributes:
            reload: Defines reloading arc.
            wait: Defines waiting in port arc.
            travel: Defines traveling-on-ship arc.
        """
        reload: str = 'ArcType.reload'
        wait: str = 'ArcType.wait'
        travel: str = 'ArcType.travel'

    class Arc:
        """ Represents arcs between place-time pairs, i.e. between nodes. Contains initial node, destination
        node, cost, id of corresponding vessel (None when reloading or waiting in port occurs), arc id, and
        type of arc. Arc can be of the following types: ArcType.reload, ArcType.wait, ArcType.travel. First
        one corresponds to reloading between ships, second one for waiting in port in some ship, and the last
        one for actual shipping.

        Attributes:
            id_: Identifier of the arc.
            from_node: The node the arc starts from.
            to_node: The node the arc arrives to.
            type_: The type of the arc.
            vessel_id: The vessel identifier (if relevant).
            cost: The arc cost for non-empty container (if relevant or computed).
            empty_cost: The arc cost for an empty container (if relevant or computed).
        """

        def __init__(self, from_node: InputData.Node,
                     to_node: InputData.Node,
                     type_: Literal[InputData.ArcType.reload, InputData.ArcType.wait, InputData.ArcType.travel],
                     vessel_id: Optional[int] = None,
                     id_: Optional[int] = None,
                     cost: Optional[float] = None,
                     empty_cost: Optional[float] = None) -> None:
            """ Initializes an Arc. Value vessel_id is None when containers wait or re-loaded between vessels.

            Args:
                from_node: The node the arc starts from.
                to_node: The node the arc arrives to.
                type_: The type of the arc.
                vessel_id: The vessel identifier (if relevant).
                id_: Identifier of the arc.
                cost: The arc cost for non-empty container (if relevant or computed).
                empty_cost: The arc cost for an empty container (if relevant or computed).
            """
            self.id_: Optional[int] = id_
            self.from_node: InputData.Node = from_node
            self.to_node: InputData.Node = to_node
            self.type_: Literal[InputData.ArcType.reload, InputData.ArcType.wait, InputData.ArcType.travel] = type_
            self.vessel_id: Optional[int] = vessel_id
            self.cost: Optional[float] = cost
            self.empty_cost: Optional[float] = empty_cost

        def __str__(self) -> str:
            """ Exports some of the attributes into string.

            Returns:
                The created export string.
            """
            return (
                "Arc: id = {0} from_node_id = {1} to_node_id = {2} "
                "type = {3} vessel_id = {4} cost = {5} empty_cost = {6}").format(
                self.id_, self.from_node.id_, self.to_node.id_,
                self.type_, self.vessel_id, self.cost, self.empty_cost
            )

        def __repr__(self) -> str:
            """ Exports some of the attributes into string.

            Returns:
                The created export string.
            """
            return self.__str__()

    class VesselPath:
        """ Represents whole vessel path in place-time network.
        Contains vessel_id and arcs in path.

        Attributes:
            id_:  Identifier of the vessel path.
            vessel_id: Identifier of the vessel.
            arcs_in_path: Arcs in the vessel path.
        """

        def __init__(self, arcs_in_path: List[InputData.Arc], vessel_id: Optional[int],
                     path_id: Optional[int] = None) -> None:
            """ Initializes VesselPath.

            Args:
                arc_in_path: The list of arcs to form the path from.
                vessel_id: The vessel identifier.
                path_id: The path identifier (if pre-initialized).
            """
            self.id_: Optional[int] = path_id
            self.vessel_id: Optional[int] = vessel_id
            self.arcs_in_path: List[InputData.Arc] = arcs_in_path

        def __str__(self) -> str:
            """ Exports the most important VesselPath attributes into string.

            Returns:
                The corresponding string.
            """
            path_text: str = "VesselPath: id = {0} vessel_id = {1}\n".format(
                self.id_, self.vessel_id
            )
            arcs_text: str = " ".join([str(arc.id_) for arc in self.arcs_in_path])
            return path_text + "arc_ids = " + arcs_text

        def __repr__(self) -> str:
            """ Exports the most important VesselPath attributes into string.

            Returns:
                The corresponding string.
            """
            return self.__str__()

    class Itinerary:
        """ Represents itineraries. Each itinerary is a sequence of ordered
        arcs, including wait and travel arcs. Itinerary has cost, id, decline
        cost, return price (for spot market), spot demand random variable.

        Attributes:
            id_: The identifier of the itinerary.
            return_price: The price returned if the customer cancels.
            prepared_capacity: The approximate capacity to get covered by this particular itinerary.
            cost: The itinerary cost for a non-empty TEU.
            empty_cost: The itinerary cost for an empty TEU.
            decline_cost: The decline cost per-TEU.
            ordered_arcs: The arcs corresponding to the itinerary.
            show_rv_func: The random variable to generate show outcome.
        """

        def __init__(self) -> None:
            """ Initializer method. """
            self.id_: Optional[int] = None
            self.return_price: Optional[float] = None
            self.prepared_capacity: Optional[float] = None
            self.cost: Optional[float] = None
            self.empty_cost: Optional[float] = None
            self.decline_cost: Optional[float] = None
            self.ordered_arcs: Optional[List[InputData.Arc]] = None
            self.show_rv_func: Optional[ShowRate] = None

        def __str__(self) -> str:
            """ Creates string representation of the most important attributes.

            Returns:
                The created string.
            """
            itinerary_text: str = ("Itinerary: id = {0} return_price = {1} prepared_capacity = {2} " 
                                   "cost = {3} empty_cost = {4} decline_cost = {5} arc_count = {6} \n").format(
                    self.id_, self.return_price, self.prepared_capacity,
                    self.cost, self.empty_cost, self.decline_cost, len(self.ordered_arcs)
                )
            arcs_text: str = "ordered_arc_ids = " + " ".join([str(arc.id_) for arc in self.ordered_arcs]) + "\n"
            show_rv_text: str = "show_rv = " + str(self.show_rv_func)
            return itinerary_text + arcs_text + show_rv_text

        def __repr__(self) -> str:
            """ Creates string representation of the most important attributes.

            Returns:
                The created string.
            """
            return self.__str__()

    class AllotmentEntry:
        """ Represents entry (A_r, p_r, p_{nr}) in allotment. Allotment consists of several allotment entry,
        each representing the arrangement for a particular itinerary.

        Attributes:
            id_: Identifier of the allotment entry.
            itinerary: The corresponding Itinerary.
            product_amount: The amount of TEU.
            cancellation_price: The price per TEU to return if the client cancels.
            price: The shipping price per-TEU.
            show_rv: Random variable to generate show outcome.
        """
        def __init__(self) -> None:
            """ Initializer method. """
            self.id_: Optional[int] = None
            self.itinerary: Optional[InputData.Itinerary] = None
            self.product_amount: Optional[int] = None
            self.cancellation_price: Optional[float] = None
            self.price: Optional[float] = None
            self.show_rv: Optional[ShowRate] = None

        def __str__(self) -> str:
            """ Creates string representation of the most important attributes.

            Returns:
                The created string representation.
            """
            entry_text: str = ("AllotmentEntry: id = {0} itinerary_id = {1} product_amount = {2} " 
                               "cancellation_price = {3} price = {4}\n").format(
                self.id_, self.itinerary.id_, self.product_amount,
                self.cancellation_price, self.price,
            )
            show_rv_text: str = "show_rv = " + str(self.show_rv)
            return entry_text + show_rv_text

        def __repr__(self) -> str:
            """ Creates string representation of the most important attributes.

            Returns:
                The created string representation.
            """
            return self.__str__()

    class Allotment:
        """ Represents single allotment like a set of allotment entries.

        Attributes:
            entries: The list of Allotment Entries.
            id_: Identifier of the allotment.
        """
        def __init__(self, entries: Optional[List[InputData.AllotmentEntry]] = None, id_: Optional[int] = None) -> None:
            """ Initializer method.

            Args:
                entries: The list of allotment entries, if formed.
                id_: Identifier of the allotment, if formed.
            """
            if entries is None:
                entries = list()
            self.entries: List[InputData.AllotmentEntry] = entries
            self.id_: Optional[int] = id_

        def add_entry(self, entry: InputData.AllotmentEntry) -> None:
            """ Adds allotment entry to allotment.

            Args:
                entry: The allotment entry to add.
            """
            self.entries.append(entry)

        def __str__(self) -> str:
            """ String representation of the main attributes.

            Returns:
                The prepared string representation.
            """
            allotment_text: str = "Allotment: id = {0} entry_cnt = {1}\n".format(self.id_, len(self.entries))
            entry_text: str = " ".join([str(entry.id_) for entry in self.entries])
            return allotment_text + "entries = " + entry_text

        def __repr__(self) -> str:
            """ String representation of the main attributes.

            Returns:
                The prepared string representation.
            """
            return self.__str__()

    class EventType(Enum):
        """ Enumeration for the event type.

        Attributes:
            pricing: Represents pricing event.
            arrival: Represents arrival event.
            cutoff: Represents cutoff event.
        """
        pricing: str = 'EventType.pricing'
        arrival: str = 'EventType.arrival'
        cutoff: str = 'EventType.cutoff'

    class Event:
        """ Stores information about an event.

        Note:
            Relative time is event's id. Note that based_node should be not None for departure, arrival.

        Attributes:
            type_: Type of the event.
            real_time: The real time of the event.
            duration: The duration of the event.
            pricing_durations: List with pricing durations.
            based_node: The node the event is based onto, if relevant.
            based_arc: The arc the event is based onto, if relevant.
            related_itinerary_ids: The list with related itinerary ids.
            demands: The list with corresponding demands.

        Note:
            The following convention is assumed: demands[idx] represents the
                demand for the itinerary related_itinerary_ids[idx].
        """
        def __init__(self, event_type: Literal[
                InputData.EventType.pricing, InputData.EventType.arrival, InputData.EventType.cutoff],
                real_time: Optional[float],
                based_arc: Optional[InputData.Arc] = None,
                based_node: Optional[InputData.Node] = None,
                relative_time: Optional[int] = None,
                related_itinerary_ids: Optional[List[int]] = None,
                duration: Optional[float] = None,
                demands: Optional[List[AbstractDemand]] = None) -> None:
            """ Initializer method.

            Args:
                event_type: The type of event (pricing | arrival | cutoff).
                real_time: The real time of the event.
                based_arc:  The arc the event is based onto, if relevant.
                based_node:  The node the event is based onto, if relevant.
                relative_time: The relative time of the event.
                related_itinerary_ids:  The list with itinerary ids.
                duration: The duration of the event.
                demands: The list with demands. The following convention is assumed: demands[idx] represents the
                    demand for the itinerary related_itinerary_ids[idx].
            """
            if related_itinerary_ids is None:
                related_itinerary_ids = list()
            if demands is None:
                demands = list()
            EventType: Type[InputData.EventType] = InputData.EventType
            self.type_: Literal[EventType.arrival, EventType.pricing, EventType.cutoff] = event_type
            self.real_time: Optional[float] = real_time
            self.relative_time: Optional[int] = relative_time
            self.duration: Optional[float] = duration
            self.pricing_durations: List[float] = list()
            self.based_node: Optional[InputData.Node] = based_node
            self.based_arc: Optional[InputData.Arc] = based_arc
            self.related_itinerary_ids: List[Any] = related_itinerary_ids
            self.demands: List[AbstractDemand] = demands

        def __str__(self) -> str:
            """ String representation with the main attributes.

            Returns:
                The prepared string representation.
            """
            based_node_text: Optional[str] = None
            based_arc_text: Optional[str] = None
            if self.based_node is not None:
                based_node_text = str(self.based_node.id_)
            if self.based_arc is not None:
                based_arc_text = str(self.based_arc.id_)
            event_text: str = ("Event: type = {0} real_time = {1} " 
                               "relative_time = {2}  duration = {3} "
                               "based_node = {4} based_arc = {5} "
                               "related_itinerary_count = {6} "
                               "demands_count = {7}").format(
                self.type_, float(self.real_time),
                self.relative_time, float(self.duration),
                based_node_text, based_arc_text,
                len(self.related_itinerary_ids),
                len(self.demands)
            )
            itinerary_id_text: str = "\nrelated_itinerary_ids = " + " ".join(
                [str(id_) for id_ in self.related_itinerary_ids]
            ) + "\n"
            demand_text: str = ""
            if self.type_ is InputData.EventType.pricing:
                index: int
                for index in range(len(self.demands)):
                    related_itinerary: Any = self.related_itinerary_ids[index]
                    demand_text += (
                        "itinerary_id = " + str(related_itinerary) + " " +
                        "demand = " + str(self.demands[index]) + "\n"
                    )
            return event_text + itinerary_id_text + demand_text

        def __repr__(self) -> str:
            """ String representation with the main attributes.

            Returns:
                The prepared string representation.
            """
            return self.__str__()

    def __init__(self) -> None:
        """ Initializer method. """

        # Arrays and instances of classes above.
        self.array_ports: List[InputData.Port] = list()
        self.array_vessels: List[InputData.VesselData] = list()
        self.array_nodes: List[InputData.Node] = list()
        self.array_arcs: List[InputData.Arc] = list()

        self.array_allotment_entries: List[InputData.AllotmentEntry] = list()
        self.array_allotments: List[InputData.Allotment] = list()
        self.select_one_groups: List[List[int]] = list()

        self.array_itineraries: List[InputData.Itinerary] = list()
        self.array_events: Optional[List[InputData.Event]] = None
        self.lease_cost: Optional[float] = None

        # Structures helping to build Input Data.
        self.pricing_allotment_geography_coefficient: Optional[List[List[float]]] = None
        self.capacity_allotment_geography_coefficient: Optional[List[List[float]]] = None
        self.pricing_spot_geography_coefficient: Optional[List[List[float]]] = None
        self.capacity_spot_geography_coefficient: Optional[List[List[float]]] = None
        self.geography_to_port: Optional[List[List[int]]] = None
        self.array_point2d_geometry: List[InputData.Point2D] = list()
        self.distance_matrix: Optional[List[List[float]]] = None
        self.vessels_in_port: Optional[List[Set[InputData.VesselData]]] = None
        self.arrival_nodes_to_port: Optional[List[List[InputData.Node]]] = None
        self.departure_nodes_from_port: Optional[List[List[InputData.Node]]] = None
        self.time_sorted_nodes: Optional[List[InputData.Node]] = None
        self.arcs_from_node: Optional[List[List[InputData.Arc]]] = None
        self.array_vessel_paths: List[InputData.VesselPath] = list()
        self.wait_arcs_from_node: Optional[List[List[InputData.Arc]]] = None
        self.travel_arcs_from_node: Optional[List[List[InputData.Arc]]] = None
        self.reload_arcs_from_node: Optional[List[List[InputData.Arc]]] = None
        self.itineraries_from_arc: Optional[List[List[InputData.Itinerary]]] = None
        self.itineraries_containing_arc: Optional[List[List[InputData.Itinerary]]] = None
        self.itineraries_to_arc: Optional[List[List[InputData.Itinerary]]] = None
        self.allotment_entries_from_arc: Optional[List[List[InputData.AllotmentEntry]]] = None
        self.allotment_entries_containing_arc: Optional[List[List[InputData.AllotmentEntry]]] = None
        self.allotment_entries_for_itinerary: Optional[List[List[InputData.AllotmentEntry]]] = None

    def clean_helping_information(self) -> None:
        """ Cleans intermediate structures that are created in the process of data generation,
        but are not required for the policy (and therefore for data output).
        """
        del self.pricing_allotment_geography_coefficient
        del self.capacity_allotment_geography_coefficient
        del self.pricing_spot_geography_coefficient
        del self.capacity_spot_geography_coefficient
        del self.geography_to_port
        del self.array_point2d_geometry
        del self.distance_matrix
        del self.vessels_in_port
        del self.arrival_nodes_to_port
        del self.departure_nodes_from_port
        del self.time_sorted_nodes
        del self.arcs_from_node
        del self.array_vessel_paths
        del self.wait_arcs_from_node
        del self.travel_arcs_from_node
        del self.reload_arcs_from_node
        del self.itineraries_from_arc
        del self.itineraries_containing_arc
        del self.itineraries_to_arc
        del self.allotment_entries_from_arc
        del self.allotment_entries_containing_arc
        del self.allotment_entries_for_itinerary
