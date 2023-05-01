from typing import Optional

from enum import Enum
import numpy
from show_rate import ShowRate


class InputData:
    """ Data given to policy. Contains information about
    ports, vessels, vessel paths, schedules, itineraries,
    temporal dynamics, allotments, demands and show rates.
    """

    # Nested classes declaration.

    class Point2D:
        """ Coordinate of point in 2D. Can be used for
        computing distances for completely artificial data.
        """

        def __init__(self, x=0., y=0.):
            """ Initializes Point2D."""
            self.x, self.y = x, y

    class Port:
        """
        Attributes:
            name: The name of the port (Optional). Only relevant for the Maersk-mined data.

        """
        def __init__(self):
            """  Initializes port values to None."""
            self.id_ = None
            self.hiring_cost = None
            self.off_hiring_cost = None
            self.load_cost = None
            self.off_load_cost = None
            self.storage_cost = None
            self.initial_container_count = None
            self.geography = None
            self.final_container_count = None
            self.name: Optional[str] = None

        def __str__(self) -> str:
            return (("Port: id = {0} hiring_cost = {1}  off_hiring_cost = {2} "
                     "load_cost = {3} off_load_cost = {4} storage_cost = {5} "
                     "initial_container_count = {6} geography = {7} "
                     "final_container_count = {8}").format(
                self.id_, self.hiring_cost, self.off_hiring_cost, self.load_cost,
                self.off_load_cost, self.storage_cost, self.initial_container_count,
                self.geography, self.final_container_count))

        def __repr__(self) -> str:
            return self.__str__()

    # Nodes can be of two types: Arrival or Departure.
    NodeType = Enum('NodeType',
                    'arrival departure')

    class Node:
        """ Represents pair of (port, time). Time is real"""

        def __init__(self, port_id, real_time, type_, id_=None):
            """ Initializes Node fields. """
            self.id_ = id_
            self.port_id = port_id
            self.real_time = real_time
            self.type_ = type_

        def __str__(self) -> str:
            return ("Node: id = {0} port_id = {1} real_time = {2}  "
                    "type = {3}").format(self.id_, self.port_id,
                                          self.real_time, self.type_)

        def __repr__(self) -> str:
            return self.__str__()

    class VesselData:
        """ Represents properties of vessel: capacity,
        speed, sequence of ports to repeat.
        """

        def __init__(self):
            """ Initializes VesselData. """
            self.id_ = None
            self.capacity = None
            self.speed_avg = None
            self.way = None

        def __str__(self) -> str:
            text_fields = "VesselData: id = {0} capacity = {1} speed_avg = {2} way_len = {3}\n".format(
                self.id_, self.capacity, self.speed_avg, len(self.way)
            )
            text_way = " ".join(map(str, self.way))
            return text_fields + "way = " + text_way

        def __repr__(self) -> str:
            return self.__str__()

    ArcType = Enum('ArcType', 'reload wait travel')

    class Arc:
        """ Represents arcs between place-time pairs, i.e.
        between nodes. Contains initial node, destination
        node, cost, id of corresponding vessel (None when
        reloading or waiting in port occurs),
        arc id, and type of arc. Arc can be of the following
        types: ArcType.reload, ArcType.wait, ArcType.travel.
        First one corresponds to reloading between ships,
        second one for waiting in port in some ship, and
        the last one for actual shipping.
        """

        def __init__(self, from_node, to_node, type_,
                     vessel_id=None, id_=None, cost=None, empty_cost=None):
            """ Initializes value for Arc.
            Value vessel_id is None when containers
            wait or re-loaded between vessels.
            """

            self.id_ = id_
            self.from_node = from_node
            self.to_node = to_node
            self.type_ = type_
            self.vessel_id = vessel_id
            self.cost = cost
            self.empty_cost = empty_cost

        def __str__(self) -> str:
            return (
                "Arc: id = {0} from_node_id = {1} to_node_id = {2} "
                "type = {3} vessel_id = {4} cost = {5} empty_cost = {6}").format(
                self.id_, self.from_node.id_, self.to_node.id_,
                self.type_, self.vessel_id, self.cost, self.empty_cost
            )

        def __repr__(self) -> str:
            return self.__str__()

    class VesselPath:
        """ Represents whole vessel path in place-time network.
        Contains vessel_id and arcs in path.
        """

        def __init__(self, arcs_in_path, vessel_id, path_id=None):
            """ Initializes VesselPath. """
            self.id_ = path_id
            self.vessel_id = vessel_id
            self.arcs_in_path = arcs_in_path

        def __str__(self) -> str:
            path_text = "VesselPath: id = {0} vessel_id = {1}\n".format(
                self.id_, self.vessel_id
            )
            arcs_text = " ".join([str(arc.id_) for arc in self.arcs_in_path])
            return path_text + "arc_ids = " + arcs_text

        def __repr__(self) -> str:
            return self.__str__()

    class Itinerary:
        """ Represents itineraries. Each itinerary is a sequence of ordered
        arcs, including wait and travel arcs. Itinerary has cost, id, decline
        cost, return price (for spot market), spot demand random variable.
        """

        def __init__(self):
            self.id_ = None
            self.return_price = None
            self.prepared_capacity = None
            self.cost = None
            self.empty_cost = None
            self.decline_cost = None
            self.ordered_arcs = None
            self.show_rv_func = None

        def __str__(self) -> str:
            itinerary_text = ("Itinerary: id = {0} return_price = {1} prepared_capacity = {2} "
                              "cost = {3} empty_cost = {4} decline_cost = {5} arc_count = {6} \n").format(
                    self.id_, self.return_price, self.prepared_capacity,
                    self.cost, self.empty_cost, self.decline_cost, len(self.ordered_arcs)
                )
            arcs_text = "ordered_arc_ids = " + " ".join([str(arc.id_) for arc in self.ordered_arcs]) + "\n"
            show_rv_text = "show_rv = " + str(self.show_rv_func)
            return itinerary_text + arcs_text + show_rv_text

        def __repr__(self) -> str:
            return self.__str__()

    class AllotmentEntry:
        """ Represents entry (A_r, p_r, p_{nr}) in allotment."""
        def __init__(self):
            self.id_ = None
            self.itinerary = None
            self.product_amount = None
            self.cancellation_price = None
            self.price = None
            self.show_rv = None

        def __str__(self):
            entry_text = ("AllotmentEntry: id = {0} itinerary_id = {1} product_amount = {2} "
                          "cancellation_price = {3} price = {4}\n").format(
                self.id_, self.itinerary.id_, self.product_amount,
                self.cancellation_price, self.price,
            )
            show_rv_text = "show_rv = " + str(self.show_rv)
            return entry_text + show_rv_text

        def __repr__(self):
            return self.__str__()

    class Allotment:
        """ Represents single allotment as set of entries."""
        def __init__(self, entries: list = None, id_: int = None):
            if entries is None:
                entries = list()
            self.entries = entries
            self.id_ = id_

        def add_entry(self, entry):
            self.entries.append(entry)

        def __str__(self):
            allotment_text = "Allotment: id = {0} entry_cnt = {1}\n".format(
                self.id_,
                len(self.entries)
            )
            entry_text = " ".join([str(entry.id_) for entry in self.entries])
            return allotment_text + "entries = " + entry_text

        def __repr__(self):
            return self.__str__()

    EventType = Enum('EventType',
                     'pricing arrival cutoff')

    class Event:
        """ Stores information about events."""
        # Relative time is event's id.
        # Note that based_node should be not None for departure, arrival.
        def __init__(self, event_type, real_time,
                     based_arc=None, based_node=None,
                     relative_time=None, related_itinerary_ids=None,
                     duration=None, demands=None):
            if related_itinerary_ids is None:
                related_itinerary_ids = list()
            if demands is None:
                demands = list()
            self.type_ = event_type
            self.real_time = real_time
            self.relative_time = relative_time
            self.duration = duration
            self.pricing_durations = []
            self.based_node = based_node
            self.based_arc = based_arc
            self.related_itinerary_ids = related_itinerary_ids
            self.demands = demands

        def __str__(self) -> str:
            based_node_text = str(None)
            based_arc_text = str(None)
            if self.based_node is not None:
                based_node_text = str(self.based_node.id_)
            if self.based_arc is not None:
                based_arc_text = str(self.based_arc.id_)
            event_text = ("Event: type = {0} real_time = {1} "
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
            itinerary_id_text = "\nrelated_itinerary_ids = " + " ".join(
                [str(id_) for id_ in self.related_itinerary_ids]
            ) + "\n"
            demand_text = ""
            if self.type_ is InputData.EventType.pricing:
                for index in range(len(self.demands)):
                    related_itinerary = self.related_itinerary_ids[index]
                    demand_text += (
                        "itinerary_id = " + str(related_itinerary) + " " +
                        "demand = " + str(self.demands[index]) + "\n"
                    )
            return event_text + itinerary_id_text + demand_text

        def __repr__(self) -> str:
            return self.__str__()

    def __init__(self):
        # Arrays and instances of classes above.
        self.array_ports = []
        self.array_vessels = []
        self.array_nodes = []
        self.array_arcs = []

        self.array_allotment_entries = []
        self.array_allotments = []
        self.select_one_groups = []

        self.array_itineraries = []
        self.array_events = None
        self.lease_cost = None

        # Structures helping to build Input Data.
        self.pricing_allotment_geography_coefficient = None
        self.capacity_allotment_geography_coefficient = None
        self.pricing_spot_geography_coefficient = None
        self.capacity_spot_geography_coefficient = None
        self.geography_to_port = None
        self.array_point2d_geometry = []
        self.distance_matrix = None
        self.vessels_in_port = None
        self.arrival_nodes_to_port = None
        self.departure_nodes_from_port = None
        self.time_sorted_nodes = None
        self.arcs_from_node = None
        self.array_vessel_paths = []
        self.wait_arcs_from_node = None
        self.travel_arcs_from_node = None
        self.reload_arcs_from_node = None
        self.itineraries_from_arc = None
        self.itineraries_containing_arc = None
        self.itineraries_to_arc = None
        self.allotment_entries_from_arc = None
        self.allotment_entries_containing_arc = None
        self.allotment_entries_for_itinerary = None

    def clean_helping_information(self):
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
