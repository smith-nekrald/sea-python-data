""" Implements RandomContainer - entity for precomputing randomness.  """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from __future__ import annotations

from generation.config import GenerationConfig
from random_builder import RandomBuilder
from random_variable import RandomVariable


class RandomContainer:
    """ Random container precomputes randomness for easier Input Data generation.

    Attributes:
        geometry_rv_container: The sub-container with geometry-related randomness.
        port_rv_container: The sub-container with port-related randomness.
        vessel_rv_container: The sub-container with vessel-related randomness.
        economic_rv_container: The sub-container with economic-related randomness.
    """

    class GeometryRVContainer:
        """ Randomness related to geometry of port locations.

        Attributes:
            x_left_coord_rv: Variable to generate x-coordinate for left geography (in 2-geographical setting).
            x_right_coord_rv: Variable to generate y-coordinate for right geography (in 2-geographical setting).
            y_coord_rv: Variable to generate y-axis coordinate.
            geography_amount_rv: Variable to generate the number of ports within a particular geography.
        """
        def __init__(self, config: GenerationConfig) -> None:
            """ Initialization method.

            Arguments:
                config: Configuration for data generation.
            """
            port_config: GenerationConfig.PortGenerationConfig = config.port_config
            self.x_left_coord_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.PORT_MIN_X, port_config.PORT_MIN_X + port_config.GEO_SZ)
            self.x_right_coord_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.PORT_MAX_X - port_config.GEO_SZ, port_config.PORT_MAX_X)
            self.y_coord_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.PORT_MIN_Y, port_config.PORT_MAX_Y)
            assert(port_config.PORT_COUNT > port_config.MIN_GEO_COUNT > 0)
            self.geography_amount_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                port_config.MIN_GEO_COUNT, port_config.PORT_COUNT - port_config.MIN_GEO_COUNT)

    class PortRVContainer:
        """ Randomness related to port generation.

        Attributes:
            initial_container_count_rv: Random variable to generate initial amount of TEU stored in port.
            final_container_count_rv: Random variable to generate final amount of TEU stored in port.
            hiring_cost_rv: Random variable to generate hiring cost in port per TEU.
            load_cost_rv: Random variable to generate loading cost in port per TEU.
            off_load_cost_rv: Random variable to generate off-loading cost in port per TEU.
            off_hiring_cost_rv: Random variable to generate off-hiring cost in port per TEU.
            storage_cost_rv: Random variable to generate storage cost in port per TEU.
        """
        def __init__(self, config: GenerationConfig) -> None:
            """  Initialization method.

            Args:
                config: Configuration for data generation.
            """
            port_config: GenerationConfig.PortGenerationConfig = config.port_config
            self.initial_container_count_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                port_config.INITIAL_LOWER, port_config.INITIAL_UPPER)
            self.final_container_count_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                port_config.FINAL_LOWER, port_config.FINAL_UPPER)
            self.hiring_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.HIRING_LOWER, port_config.HIRING_UPPER)
            self.load_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.LOAD_LOWER, port_config.LOAD_UPPER)
            self.off_load_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.OFF_LOAD_LOWER, port_config.OFF_LOAD_UPPER)
            self.off_hiring_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.OFF_HIRING_LOWER, port_config.OFF_HIRING_UPPER)
            self.storage_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.MIN_STORAGE_COST, port_config.MAX_STORAGE_COST)

    class VesselRVContainer:
        """ Randomness related to vessel generation.

        Attributes:
            way_point_rv: Random variable to generate vessel way ports.
            way_len_rv: Random variable to generate vessel way length.
            teu_rv: Random variable to generate vessel capacity in TEU.
            speed_rv: Random variable to generate vessel velocity in TEU.
            shift_rv: Random variable to generate cutoff shift duration.
            wait_rv: Random variable to generate wait-in-port duration.
        """
        def __init__(self, config: GenerationConfig) -> None:
            """  Initialization method.

            Args:
                config: Configuration for data generation.
            """
            vessel_config: GenerationConfig.VesselGenerationConfig = config.vessel_config
            port_config: GenerationConfig.PortGenerationConfig = config.port_config
            self.way_point_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                0, port_config.PORT_COUNT - 1)
            self.way_len_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                vessel_config.MIN_CIRCLE_LEN, vessel_config.MAX_CIRCLE_LEN)
            self.teu_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                config.vessel_config.MIN_TEU_SIZE, config.vessel_config.MAX_TEU_SIZE)
            self.speed_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_SPEED, vessel_config.MAX_SPEED)
            self.shift_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_SHIFT, vessel_config.MAX_SHIFT)
            self.wait_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_WAIT, vessel_config.MAX_WAIT)

    class EconomyRVContainer:
        """ Randomness related to economic parameters.

        Attributes:
            allotment_entry_count_rv: Random variable to generate the number of allotment entries per itinerary.
            allotment_size_rv: Random variable to generate the number of allotment entries per allotment.
            group_size_rv: Random variable to generate the size of select-one-groups (groups of allotments,
                among the allotments inside each group, only one allotment is selected).
            spot_show_ratio_generator_rv: Random variable to generate spot market show ratio.
            long_show_ratio_generator_rv:  Random variable to generate allotment show ratio.
            allotment_price_fluctuation_rv: Random variable to generate allotment price fluctuation.
            lease_cost_rv: Random variable to generate lease cost.
            store_itinerary_rv: Random variable to generate the probability to select each generate itinerary.
                Since the total itinerary amount generated is somewhat big, only a randomly selected fraction
                lands to the input data.
        """
        def __init__(self, config: GenerationConfig) -> None:
            """  Initialization method.

            Args:
                config: Configuration for data generation.
            """
            economic_config: GenerationConfig.EconomicConfig = config.economic_config
            self.allotment_entry_count_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                economic_config.MIN_ALLOTMENT_ENTRIES_PER_ITINERARY,
                economic_config.MAX_ALLOTMENT_ENTRIES_PER_ITINERARY)
            self.allotment_size_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                economic_config.MIN_ENTRIES_IN_ALLOTMENT, economic_config.MAX_ENTRIES_IN_ALLOTMENT)
            self.group_size_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                economic_config.MIN_GROUP_SIZE, economic_config.MAX_GROUP_SIZE)
            self.spot_show_ratio_generator_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                economic_config.SPOT_SHOW_MIN_PROBA, economic_config.SPOT_SHOW_MAX_PROBA)
            self.long_show_ratio_generator_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                economic_config.LONG_SHOW_MIN_PROBA, economic_config.LONG_SHOW_MAX_PROBA)
            self.allotment_price_fluctuation_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                economic_config.ALLOTMENT_PRICE_FLUCTUATION_MIN, economic_config.ALLOTMENT_PRICE_FLUCTUATION_MAX)
            self.lease_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                economic_config.LEASE_COST_MIN, economic_config.LEASE_COST_MAX)
            self.store_itinerary_rv: RandomVariable = RandomBuilder.create_binomial(
                1, economic_config.ITINERARY_SELECTION_RATIO)

# Logic section for RandomCreator.

    def __init__(self, config: GenerationConfig) -> None:
        """  Initialization method.

        Args:
            config: Configuration for data generation.
        """
        self.geometry_rv_container: RandomContainer.GeometryRVContainer = self.GeometryRVContainer(config)
        self.port_rv_container: RandomContainer.PortRVContainer = self.PortRVContainer(config)
        self.vessel_rv_container: RandomContainer.VesselRVContainer = self.VesselRVContainer(config)
        self.economic_rv_container: RandomContainer.EconomyRVContainer = self.EconomyRVContainer(config)
