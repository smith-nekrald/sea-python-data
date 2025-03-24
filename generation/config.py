""" Specifies configuration for dataset generation, alongside with the relevant file IO. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Any
from typing import List
from typing import Literal
from typing import TextIO
from typing import Tuple
from typing import Type
import logging

from demand import DemandType


class GenerationConfig:
    """ Configuration for dataset generation.

    Attributes:
        USE_PRICING_STAGES: Flag about whether to use pricing stages.
        USE_INPUT_MAERSK: Flag about whether to use Maersk-related data.
        USE_INPUT_SIMPLE_CYCLES: If to use simple cycles for the simplest input.
        SIMPLE_CYCLE_COUNT: Number of simple cycles to generate, if simplest scenario is selected.
        INFINITY: Big float number, for optimization-related initializations.
        RANDSEED: Random seed, for controlled randomness.
        SAMPLES_COUNT: Number of samples to generate. Multiple samples allow for confidence intervals.
        SPOT_DEMAND_TYPE: Type of sport market demand.
        LONG_DEMAND_TYPE: Type of allotment market demand.
        PRICING_SPOT_GEOGRAPHY_COEFF: Coefficients for spot market pricing.
        CAPACITY_SPOT_GEOGRAPHY_COEFF: Coefficients for spot market capacities.
        PRICING_LONG_GEOGRAPHY_COEFF: Coefficients for allotment market pricing.
        CAPACITY_LONG_GEOGRAPHY_COEFF: Coefficients for allotment market capacities.
        port_config: Configuration for port generation.
        vessel_config: Configuration for vessel generation.
        economic_config: Configuration for generating prices and client behavior.
        event_config: Configuration for event generation.
        nonstationary_config: Configuration for event demand base drifts.
        shock_config: Configuration for shocks applied to validation data.
    """

    class PortGenerationConfig:
        """ Configuration for port generation.

        Attributes:
            HIRING_LOWER: Lower bound on the container hiring cost per-TEU.
            HIRING_UPPER: Upper bound on the container hiring cost per-TEU.
            OFF_HIRING_LOWER: Lower bound on the container off-hiring cost per-TEU.
            OFF_HIRING_UPPER: Upper bound on the container off-hiring cost per-TEU.
            HIRING_ADJUST_COEF: Coefficient to increase hiring cost in more expensive geographies.
                This parameter facilitates empty container transportations.
            LOAD_LOWER: Lower bound on the container loading cost per-TEU.
            LOAD_UPPER: Upper bound on the container loading cost per-TEU.
            OFF_LOAD_LOWER: Lower bound on the container off-loading cost per-TEU.
            OFF_LOAD_UPPER: Upper bound on the container off-loading cost per-TEU.
            INITIAL_LOWER: Lower bound on the initial container count in port.
            INITIAL_UPPER: Upper bound on the initial container count in port.
            FINAL_LOWER: Lower bound on the initial container count in port.
            FINAL_UPPER: Upper bound on the initial container count in port.
            PORT_COUNT: The number of ports to generate.
            PORT_MIN_X: Minimal x-coordinate for each port.
            PORT_MAX_X: Maximal x-coordinate for each port.
            PORT_MIN_Y: Minimal y-coordinate for each port.
            PORT_MAX_Y: Maximal y-coordinate for each port.
            GEOGRAPHY_COUNT: The number of geographic regions.
            GEO_SZ: Size of each geographic entity. Each port is expected to get its location x-coordinate
                within GEO_SZ from geographic entity.
            MIN_GEO_COUNT: The minimal number of ports within each geographical region.
            MIN_STORAGE_COST: Lower bound on the container storage cost per-TEU.
            MAX_STORAGE_COST: Upper bound on the container storage cost per-TEU.
        """
        def __init__(self) -> None:
            """ Initializer method. """
            self.HIRING_LOWER: float = 22.
            self.HIRING_UPPER: float = 30.
            self.OFF_HIRING_LOWER: float = 15.
            self.OFF_HIRING_UPPER: float = 20.
            self.HIRING_ADJUST_COEF: float = 2.
            self.LOAD_LOWER: float = 10.
            self.LOAD_UPPER: float = 15.
            self.OFF_LOAD_LOWER: float = 10.
            self.OFF_LOAD_UPPER: float = 15.
            self.INITIAL_LOWER: int = 0
            self.INITIAL_UPPER: int = 0
            self.FINAL_LOWER: int = 0
            self.FINAL_UPPER: int = 0
            self.PORT_COUNT: int = 15
            self.PORT_MIN_X: float = 0.
            self.PORT_MAX_X: float = 2300.
            self.PORT_MIN_Y: float = 0.
            self.PORT_MAX_Y: float = 1500.
            self.GEOGRAPHY_COUNT: int = 2
            self.GEO_SZ: float = 100.0
            self.MIN_GEO_COUNT: int = 2
            self.MIN_STORAGE_COST: float = 10.
            self.MAX_STORAGE_COST: float = 20.

        def restore_types(self) -> None:
            """ Restores attribute types. """
            self.HIRING_LOWER = float(self.HIRING_LOWER)
            self.HIRING_UPPER = float(self.HIRING_UPPER)
            self.OFF_HIRING_LOWER = float(self.OFF_HIRING_LOWER)
            self.OFF_HIRING_UPPER = float(self.OFF_HIRING_UPPER)
            self.HIRING_ADJUST_COEF = float(self.HIRING_ADJUST_COEF)
            self.LOAD_LOWER = float(self.LOAD_LOWER)
            self.LOAD_UPPER = float(self.LOAD_UPPER)
            self.OFF_LOAD_LOWER = float(self.OFF_LOAD_LOWER)
            self.OFF_LOAD_UPPER = float(self.OFF_LOAD_UPPER)
            self.INITIAL_LOWER = int(self.INITIAL_LOWER)
            self.INITIAL_UPPER = int(self.INITIAL_UPPER)
            self.FINAL_LOWER = int(self.FINAL_LOWER)
            self.FINAL_UPPER = int(self.FINAL_UPPER)
            self.PORT_COUNT = int(self.PORT_COUNT)
            self.PORT_MIN_X = float(self.PORT_MIN_X)
            self.PORT_MAX_X = float(self.PORT_MAX_X)
            self.PORT_MIN_Y = float(self.PORT_MIN_Y)
            self.PORT_MAX_Y = float(self.PORT_MAX_Y)
            self.GEOGRAPHY_COUNT = int(self.GEOGRAPHY_COUNT)
            self.GEO_SZ = float(self.GEO_SZ)
            self.MIN_GEO_COUNT = int(self.MIN_GEO_COUNT)
            self.MIN_STORAGE_COST = float(self.MIN_STORAGE_COST)
            self.MAX_STORAGE_COST = float(self.MAX_STORAGE_COST)

    class VesselGenerationConfig:
        """ Configuration for creating vessels.

        Attributes:
            VESSEL_COUNT: Number of vessels in the company.
            MIN_CIRCLE_LEN: Lower bound on the number of ports in each circular itinerary.
                We assume that vessels travel in circles.
            MAX_CIRCLE_LEN: Upper bound on the number of ports in each circular itinerary.
            MIN_TEU_SIZE: Lower bound on the vessel TEU capacity.
            MAX_TEU_SIZE: Upper bound on the vessel TEU capacity.
            SINGLE_PERIOD: The length of a period in days. E.g. 7 days stays for one week.
            FULL_TIME_PERIOD: The length of a complete season in days.
            FORWARD_LOOK: The number of days to consider waiting in the port before reloading
                on another ship. Helps to build itineraries.
            MIN_WAIT: Lower bound on the waiting time in ports (in days).
            MAX_WAIT: Upper bound on the waiting time in ports (in days).
            MIN_SHIFT: Lower bound on the original waiting time before the cycle starts (in days).
            MAX_SHIFT: Upper bound on the original waiting time before the cycle starts (in days).
            MIN_SPEED: Lower bound on the vessel velocity.
            MAX_SPEED: Upper bound on the vessel velocity.
        """
        def __init__(self) -> None:
            """ Initialization method. """
            self.VESSEL_COUNT: int = 10
            self.MIN_CIRCLE_LEN: int = 0
            self.MAX_CIRCLE_LEN: int= 7
            self.MIN_TEU_SIZE: int = 1000
            self.MAX_TEU_SIZE: int = 20000
            # All period lengths are measured in days.
            self.SINGLE_PERIOD: int = 7  # Stands for 1 week.
            self.FULL_TIME_PERIOD: int = 26 * self.SINGLE_PERIOD  # Stands for 26 weeks.
            self.FORWARD_LOOK: int = 3 * self.SINGLE_PERIOD
            # Wait periods on arrivals.
            self.MIN_WAIT: float = 0.3
            self.MAX_WAIT: float = 1.2
            # Time before start of period.
            self.MIN_SHIFT: float = 0.
            self.MAX_SHIFT: float = 6.
            # Speed diapason for vessels.
            self.MIN_SPEED: float = 450.
            self.MAX_SPEED: float = 500.

        def restore_types(self) -> None:
            """ Restores attribute types."""
            self.VESSEL_COUNT = int(self.VESSEL_COUNT)
            self.MIN_CIRCLE_LEN = int(self.MIN_CIRCLE_LEN)
            self.MAX_CIRCLE_LEN = int(self.MAX_CIRCLE_LEN)
            self.MIN_TEU_SIZE = int(self.MIN_TEU_SIZE)
            self.MAX_TEU_SIZE = int(self.MAX_TEU_SIZE)
            self.SINGLE_PERIOD = int(self.SINGLE_PERIOD)
            self.FULL_TIME_PERIOD = int(self.FULL_TIME_PERIOD)
            self.FORWARD_LOOK = int(self.FORWARD_LOOK)
            self.MIN_WAIT = float(self.MIN_WAIT)
            self.MAX_WAIT = float(self.MAX_WAIT)
            self.MIN_SHIFT = float(self.MIN_SHIFT)
            self.MAX_SHIFT = float(self.MAX_SHIFT)
            self.MIN_SPEED = float(self.MIN_SPEED)
            self.MAX_SPEED = float(self.MAX_SPEED)

    class EconomicConfig:
        """ Configures pricing and customer behavior.

        Attributes:
            COST_PER_MILE: Cost per mile, component in the price base.
            SPOT_SHOW_MIN_PROBA: Lower bound on show probability in spot market.
            SPOT_SHOW_MAX_PROBA: Upper bound on show probability in spot market.
            LONG_SHOW_MIN_PROBA: Lower bound on show probability in allotment market.
            LONG_SHOW_MAX_PROBA: Upper bound on show probability in allotment market.
            LONG_RETURN_RATIO: The fraction of original price returned if allotment client cancels.
            MIN_ALLOTMENT_ENTRIES_PER_ITINERARY: Lower bound on the number of allotments per itinerary.
            MAX_ALLOTMENT_ENTRIES_PER_ITINERARY: Upper bound on the number of allotments per itinerary.
            MIN_ENTRIES_IN_ALLOTMENT: Lower bound on the number of entries in each allotment.
            MAX_ENTRIES_IN_ALLOTMENT: Upper bound on the number of entries in each allotment.
            MIN_GROUP_SIZE: Lower bound on group size.
            MAX_GROUP_SIZE: Upper bound on group size.
            ALLOTMENT_PRICE_FLUCTUATION_MIN: Lower bound on allotment price fluctuation.
            ALLOTMENT_PRICE_FLUCTUATION_MAX: Upper bound on allotment price fluctuation.
            COST_RATIO_POWER: Power ratio for the cost base, to make prices non-linear in distance.
            SENSITIVITY_RATIO_POWER: Power ratio for the cost base when computing sensitivity.
            SPOT_RETURN_RATIO: The fraction of original price returned if spot client cancels.
            LEASE_COST_MIN: Lower bound on lease cost.
            LEASE_COST_MAX: Upper bound on lease cost.
            DECLINE_COST_RATIO: If the firm declines transportation, the firm pays original price times this ratio.
            ITINERARY_SELECTION_RATIO: After itinerary is built, the itinerary remains with this probability.
        """
        def __init__(self) -> None:
            """ Initialization method. """
            self.COST_PER_MILE: float = 30.0
            self.SPOT_SHOW_MIN_PROBA: float = 0.8
            self.SPOT_SHOW_MAX_PROBA: float = 0.95
            self.LONG_SHOW_MIN_PROBA: float = 0.6
            self.LONG_SHOW_MAX_PROBA: float = 0.9
            self.LONG_RETURN_RATIO: float = 0.8
            self.MIN_ALLOTMENT_ENTRIES_PER_ITINERARY: int = 1
            self.MAX_ALLOTMENT_ENTRIES_PER_ITINERARY: int = 6
            self.MIN_ENTRIES_IN_ALLOTMENT: int = 1
            self.MAX_ENTRIES_IN_ALLOTMENT: int = 4
            self.MIN_GROUP_SIZE: int = 1
            self.MAX_GROUP_SIZE: int = 3
            self.ALLOTMENT_PRICE_FLUCTUATION_MIN: float = -5.0
            self.ALLOTMENT_PRICE_FLUCTUATION_MAX: float = 5.0
            self.COST_RATIO_POWER: float = 0.95
            self.SENSITIVITY_RATIO_POWER: float = 0.98
            self.SPOT_RETURN_RATIO: float = 0.6
            self.LEASE_COST_MIN: float = 18.0
            self.LEASE_COST_MAX: float = 23.0
            self.DECLINE_COST_RATIO: float = 5.0
            self.ITINERARY_SELECTION_RATIO: float = 0.7

        def restore_types(self) -> None:
            """ Method to restore attribute types. """
            self.COST_PER_MILE = float(self.COST_PER_MILE)
            self.SPOT_SHOW_MIN_PROBA = float(self.SPOT_SHOW_MIN_PROBA)
            self.SPOT_SHOW_MAX_PROBA = float(self.SPOT_SHOW_MAX_PROBA)
            self.LONG_SHOW_MIN_PROBA = float(self.LONG_SHOW_MIN_PROBA)
            self.LONG_SHOW_MAX_PROBA = float(self.LONG_SHOW_MAX_PROBA)
            self.LONG_RETURN_RATIO = float(self.LONG_RETURN_RATIO)
            self.MIN_ALLOTMENT_ENTRIES_PER_ITINERARY = int(self.MIN_ALLOTMENT_ENTRIES_PER_ITINERARY)
            self.MAX_ALLOTMENT_ENTRIES_PER_ITINERARY = int(self.MAX_ALLOTMENT_ENTRIES_PER_ITINERARY)
            self.MIN_ENTRIES_IN_ALLOTMENT = int(self.MIN_ENTRIES_IN_ALLOTMENT)
            self.MAX_ENTRIES_IN_ALLOTMENT = int(self.MAX_ENTRIES_IN_ALLOTMENT)
            self.MIN_GROUP_SIZE = int(self.MIN_GROUP_SIZE)
            self.MAX_GROUP_SIZE = int(self.MAX_GROUP_SIZE)
            self.ALLOTMENT_PRICE_FLUCTUATION_MIN = float(self.ALLOTMENT_PRICE_FLUCTUATION_MIN)
            self.ALLOTMENT_PRICE_FLUCTUATION_MAX = float(self.ALLOTMENT_PRICE_FLUCTUATION_MAX)
            self.COST_RATIO_POWER = float(self.COST_RATIO_POWER)
            self.SENSITIVITY_RATIO_POWER = float(self.SENSITIVITY_RATIO_POWER)
            self.SPOT_RETURN_RATIO = float(self.SPOT_RETURN_RATIO)
            self.LEASE_COST_MIN = float(self.LEASE_COST_MIN)
            self.LEASE_COST_MAX = float(self.LEASE_COST_MAX)
            self.DECLINE_COST_RATIO = float(self.DECLINE_COST_RATIO)
            self.ITINERARY_SELECTION_RATIO = float(self.ITINERARY_SELECTION_RATIO)

    class EventConfig:
        """ Event Configuration.

        Attributes:
             TIME_MAX: The length of considered time horizon.
             CUTOFF_SHIFT: Cutoff duration before the itinerary starts. This is when the itinerary cut-off happens.
             START_PRICING_SHIFT: Pricing starts in START_PRICING_SHIFT days before the itinerary departure.
             DEPARTURE_SHIFT: The first departure happens not earlier
                    than after DEPARTURE_SHIFT days from the period start.
             PRICING_STAGES: The number of pricing stages per itinerary.
        """
        def __init__(self) -> None:
            """ Initialization method."""
            self.TIME_MAX: int = 365
            self.CUTOFF_SHIFT: int = 4
            self.START_PRICING_SHIFT: int = 90
            self.DEPARTURE_SHIFT: int = 100
            self.PRICING_STAGES: int = 4

        def restore_types(self) -> None:
            """ Restores attribute types. """
            self.TIME_MAX = int(self.TIME_MAX)
            self.CUTOFF_SHIFT = int(self.CUTOFF_SHIFT)
            self.START_PRICING_SHIFT = int(self.START_PRICING_SHIFT)
            self.DEPARTURE_SHIFT = int(self.DEPARTURE_SHIFT)
            self.PRICING_STAGES = int(self.PRICING_STAGES)

    class NonstationaryConfig:
        """ Configures non-stationary modifications for the spot market demand base.

        Attributes:
            RANGE_MIN: Minimal multiplying coefficient.
            RANGE_MAX: Maximal multiplying coefficient.
            USE_BROWNIAN_MOTION: If 1, Brownian motion is used. If 0, no Brownian motion.
            BROWNIAN_SCALE: Scale of Brownian motion process.
            BROWNIAN_DRIFT: Drift of Brownian motion process.
            USE_AUTOREGRESSIVE: If 1, Autoregressive process is used. If 0, no Autoregressive process.
            AUTOREGRESSIVE_MA: Moving average of the ARMA process.
            AUTOREGRESSIVE_AR: Autoregression coefficient of the ARMA process.
        """
        def __init__(self) -> None:
            """ Initializer method. """
            self.RANGE_MIN: float = 0.3
            self.RANGE_MAX: float = 3.0

            self.USE_BROWNIAN_MOTION: int = 1
            self.BROWNIAN_SCALE: float = 0.1
            self.BROWNIAN_DRIFT: float = 0.01

            self.USE_AUTOREGRESSIVE: int = 1
            self.AUTOREGRESSIVE_MA: float = 0.5
            self.AUTOREGRESSIVE_AR: float = 0.7

        def restore_types(self) -> None:
            """ Restore attribute types. """
            self.RANGE_MIN = float(self.RANGE_MIN)
            self.RANGE_MAX = float(self.RANGE_MAX)
            self.USE_BROWNIAN_MOTION = int(self.USE_BROWNIAN_MOTION)
            self.BROWNIAN_DRIFT = float(self.BROWNIAN_DRIFT)
            self.BROWNIAN_SCALE = float(self.BROWNIAN_SCALE)
            self.USE_AUTOREGRESSIVE = int(self.USE_AUTOREGRESSIVE)
            self.AUTOREGRESSIVE_MA = float(self.AUTOREGRESSIVE_MA)
            self.AUTOREGRESSIVE_AR = float(self.AUTOREGRESSIVE_AR)

    class ShockConfig:
        """ Configuration for shock process. Shock is only applied on the
        market (validation) level, independently at different market sets.
        The shocks reflect unexpected duties and taxes imposed by governments.

        Attributes:
            N_SHOCK_EVENTS: Number of shock transformations.
            SHOCK_PLACES_MIN: Minimal number of routes to shock.
            SHOCK_PLACES_MAX: Maximal number of routes to shock.
            SHOCK_IMPACT_MIN: Minimal impact scale of the shock.
            SHOCK_IMPACT_MAX: Maximal impact scale of the shock.
        """
        def __init__(self) -> None:
            """ Initialization method. """
            self.N_SHOCK_EVENTS: int = 0
            self.SHOCK_PLACES_MIN: int = 2
            self.SHOCK_PLACES_MAX: int = 5
            self.SHOCK_IMPACT_MIN: float = 0.3
            self.SHOCK_IMPACT_MAX: float = 6.

        def restore_types(self) -> None:
            """ Restore attribute types. """
            self.N_SHOCK_EVENTS = int(self.N_SHOCK_EVENTS)
            self.SHOCK_PLACES_MIN = int(self.SHOCK_PLACES_MIN)
            self.SHOCK_PLACES_MAX = int(self.SHOCK_PLACES_MAX)
            self.SHOCK_IMPACT_MIN = float(self.SHOCK_IMPACT_MIN)
            self.SHOCK_IMPACT_MAX = float(self.SHOCK_IMPACT_MAX)

    def __init__(self) -> None:
        """ Initialization method."""
        self.USE_PRICING_STAGES: bool = True
        self.USE_INPUT_MAERSK: bool = False
        self.USE_INPUT_SIMPLE_CYCLES: bool = True
        self.SIMPLE_CYCLE_COUNT: int = 5
        self.INFINITY: float = 1e100
        self.RANDSEED: int = 3
        self.SAMPLES_COUNT: int = 5
        self.SPOT_DEMAND_TYPE: Literal[DemandType.exponential, DemandType.linear] = DemandType.exponential
        self.LONG_DEMAND_TYPE: Literal[DemandType.exponential, DemandType.linear] = DemandType.exponential
        self.PRICING_SPOT_GEOGRAPHY_COEFF: List[List[float]] = [[0.1, 1.0], [0.5, 0.1]]
        self.CAPACITY_SPOT_GEOGRAPHY_COEFF: List[List[float]] = [[0.35, 0.4], [0.3, 0.34]]
        self.PRICING_LONG_GEOGRAPHY_COEFF: List[List[float]] = [[0.1, 1.5], [0.8, 0.1]]
        self.CAPACITY_LONG_GEOGRAPHY_COEFF: List[List[float]] = [[0.35, 0.4], [0.3, 0.34]]
        self.port_config: GenerationConfig.PortGenerationConfig = GenerationConfig.PortGenerationConfig()
        self.vessel_config: GenerationConfig.VesselGenerationConfig = GenerationConfig.VesselGenerationConfig()
        self.economic_config: GenerationConfig.EconomicConfig = GenerationConfig.EconomicConfig()
        self.event_config: GenerationConfig.EventConfig = GenerationConfig.EventConfig()
        self.nonstationary_config: GenerationConfig.NonstationaryConfig = GenerationConfig.NonstationaryConfig()
        self.shock_config: GenerationConfig.ShockConfig = GenerationConfig.ShockConfig()


def _print_matrix(matrix: List[List[Any]], name: str, output_file: TextIO) -> None:
    """ Auxiliary function to print 2-dimensional matrix.

    Args:
         matrix: The matrix to print. Square matrices are expected.
         name: The title to print before printing matrix.
         output_file: The file to print the matrix into.
    """
    print(name, file=output_file)
    matrix_size: int = len(matrix)
    print("MATRIX_SIZE", matrix_size, file=output_file)
    idx: int; jdx: int
    for idx in range(matrix_size):
        for jdx in range(matrix_size):
            print(matrix[idx][jdx], sep=' ', end=' ', file=output_file)
        print("", file=output_file)


def write_config(config: GenerationConfig, file_address: str) -> None:
    """ Writes generation config to a file specified by file_address.

    Args:
        config: Generation configuration.
        file_address: The address of file to export.
    """
    output_file: TextIO
    with open(file_address, "w") as output_file:
        print("RANDSEED", config.RANDSEED, file=output_file)
        print("SAMPLES_COUNT", config.SAMPLES_COUNT, file=output_file)
        print("USE_PRICING_STAGES", config.USE_PRICING_STAGES, file=output_file)
        print("USE_INPUT_MAERSK", config.USE_INPUT_MAERSK, file=output_file)
        print("USE_INPUT_SIMPLE_CYCLES", config.USE_INPUT_SIMPLE_CYCLES, file=output_file)
        print("SIMPLE_CYCLE_COUNT", config.SIMPLE_CYCLE_COUNT, file=output_file)
        print("INFINITY", config.INFINITY, file=output_file)
        print("SPOT_DEMAND_TYPE", config.SPOT_DEMAND_TYPE, file=output_file)
        print("LONG_DEMAND_TYPE", config.LONG_DEMAND_TYPE, file=output_file)
        _print_matrix(
            config.PRICING_SPOT_GEOGRAPHY_COEFF, name="PRICING_SPOT_GEOGRAPHY_COEFF", output_file=output_file)
        _print_matrix(
            config.PRICING_LONG_GEOGRAPHY_COEFF, name="PRICING_LONG_GEOGRAPHY_COEFF", output_file=output_file)
        _print_matrix(
            config.CAPACITY_SPOT_GEOGRAPHY_COEFF, name="CAPACITY_SPOT_GEOGRAPHY_COEFF", output_file=output_file)
        _print_matrix(
            config.CAPACITY_LONG_GEOGRAPHY_COEFF, name="CAPACITY_LONG_GEOGRAPHY_COEFF", output_file=output_file)
        configs: List[Any] = [config.port_config, config.vessel_config, config.economic_config,
                              config.event_config, config.nonstationary_config, config.shock_config]
        names: List[str] = ["PortConfig", "VesselConfig", "EconomicConfig",
                            "EventConfig", "NonstationaryConfig", "ShockConfig"]
        entry_config: Any; config_name: str
        for entry_config, config_name in zip(configs, names):
            print(config_name, len(entry_config.__dict__), file=output_file)
            targets: List[Tuple[str, Any]] = list()
            key: str; value: Any
            for key, value in entry_config.__dict__.items():
                targets.append((key, value))
            targets.sort()
            for key, value in targets:
                print(key, value, file=output_file)


def _read_str_config(input_file: TextIO, config_type: Type[Any], config_name: str) -> Any:
    """ Reads sub-config. The read values are stored in string format.

    Args:
        input_file: The file to read config from.
        config_type: The type of config read.
        config_name: The name of config in the export.

    Returns:
        The freshly read config. The read values are stored in string format.
    """
    line_config: List[str] = input_file.readline().split()
    if len(line_config) == 0:
        logging.info(f"Config {config_name} information is unavailable. Setting to default. ")
        return config_type()
    assert line_config[0] == config_name, f"Inconsistent config name: {line_config[0]} vs {config_name}"
    values_count: int = int(line_config[1])
    config: Any = config_type()
    idx: int
    for idx in range(values_count):
        line: List[str] = input_file.readline().split()
        config.__dict__[line[0]] = line[1]
    return config


def _read_demand_type(input_file: TextIO) -> Literal[DemandType.linear, DemandType.exponential]:
    """ Reads demand type.

    Args:
        input_file: Input file to read from.

    Returns:
        The freshly read demand type.
    """
    line_demand_type: List[str] = input_file.readline().split()
    if line_demand_type[1] == "DemandType.linear":
        return DemandType.linear
    elif line_demand_type[1] == "DemandType.exponential":
        return DemandType.exponential
    else:
        raise ValueError("Demand of unknown type")


def _read_matrix(input_file: TextIO) -> List[List[float]]:
    """ Reads square float matrix.

    Args:
        input_file: The file to read from.

    Returns:
        The freshly read square float matrix.
    """
    input_file.readline().split()
    line_size: List[str] = input_file.readline().split()
    matrix_size: int = int(line_size[1])
    matrix: List[List[float]] = [[0. for _ in range(matrix_size)] for _ in range(matrix_size)]
    idx: int; jdx: int
    for idx in range(matrix_size):
        line_row: List[str] = input_file.readline().split()
        for jdx in range(matrix_size):
            matrix[idx][jdx] = float(line_row[jdx])
    return matrix


def read_config(file_address: str) -> GenerationConfig:
    """ Reads generation config from the file available at file_address.

    Args:
        file_address: The address of file to read from.

    Returns:
         The freshly read generation config.
    """
    config: GenerationConfig = GenerationConfig()
    input_file: TextIO
    with open(file_address, "r") as input_file:
        line_randseed: List[str] = input_file.readline().split()
        config.RANDSEED = int(line_randseed[1])
        line_samples_count: List[str] = input_file.readline().split()
        config.SAMPLES_COUNT = int(line_samples_count[1])
        line_pricing_stages: List[str] = input_file.readline().split()
        config.USE_PRICING_STAGES = (line_pricing_stages[1] == 'True')
        line_maersk: List[str] = input_file.readline().split()
        config.USE_INPUT_MAERSK = (line_maersk[1] == 'True')
        line_simple_input: List[str] = input_file.readline().split()
        config.USE_INPUT_SIMPLE_CYCLES = (line_simple_input[1] == 'True')
        line_cycle_count: List[str] = input_file.readline().split()
        config.SIMPLE_CYCLE_COUNT = int(line_cycle_count[1])
        line_infinity: List[str] = input_file.readline().split()
        config.INFINITY = float(line_infinity[1])
        config.SPOT_DEMAND_TYPE = _read_demand_type(input_file)
        config.LONG_DEMAND_TYPE = _read_demand_type(input_file)
        config.PRICING_SPOT_GEOGRAPHY_COEFF = _read_matrix(input_file)
        config.PRICING_LONG_GEOGRAPHY_COEFF = _read_matrix(input_file)
        config.CAPACITY_SPOT_GEOGRAPHY_COEFF = _read_matrix(input_file)
        config.CAPACITY_LONG_GEOGRAPHY_COEFF = _read_matrix(input_file)
        port_config: GenerationConfig.PortGenerationConfig = _read_str_config(
            input_file, GenerationConfig.PortGenerationConfig, config_name="PortConfig")
        port_config.restore_types()
        config.port_config = port_config
        vessel_config: GenerationConfig.VesselGenerationConfig = _read_str_config(
            input_file, GenerationConfig.VesselGenerationConfig, config_name="VesselConfig")
        vessel_config.restore_types()
        config.vessel_config = vessel_config
        economic_config: GenerationConfig.EconomicConfig = _read_str_config(
            input_file, GenerationConfig.EconomicConfig, config_name="EconomicConfig")
        economic_config.restore_types()
        config.economic_config = economic_config
        event_config: GenerationConfig.EventConfig = _read_str_config(
            input_file, GenerationConfig.EventConfig, config_name="EventConfig")
        event_config.restore_types()
        config.event_config = event_config
        nonstationary_config: GenerationConfig.NonstationaryConfig = _read_str_config(
            input_file, GenerationConfig.NonstationaryConfig, config_name="NonstationaryConfig")
        nonstationary_config.restore_types()
        config.nonstationary_config = nonstationary_config
        shock_config: GenerationConfig.ShockConfig = _read_str_config(
            input_file, GenerationConfig.ShockConfig, config_name="ShockConfig")
        shock_config.restore_types()
        config.shock_config = shock_config

    return config
