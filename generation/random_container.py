""" Implements RandomContainer - entity for precomputing randomness.  """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025
from __future__ import annotations

from typing import Optional
from typing import List
from typing import Union

import numpy
import random
from stochastic.processes.continuous import BrownianMotion
from statsmodels.tsa.arima_process import ArmaProcess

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
        nonstationary_rv_container: The sub-container with drift-related randomness.
        shock_rv_container: The sub-container with shock-related randomness.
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
            assert 0. < port_config.HIRING_LOWER < port_config.HIRING_UPPER
            self.load_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.LOAD_LOWER, port_config.LOAD_UPPER)
            assert 0. < port_config.LOAD_LOWER < port_config.LOAD_UPPER
            self.off_load_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.OFF_LOAD_LOWER, port_config.OFF_LOAD_UPPER)
            assert 0. < port_config.OFF_LOAD_LOWER < port_config.OFF_LOAD_UPPER
            self.off_hiring_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.OFF_HIRING_LOWER, port_config.OFF_HIRING_UPPER)
            assert 0. < port_config.OFF_HIRING_LOWER < port_config.OFF_HIRING_UPPER
            self.storage_cost_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                port_config.MIN_STORAGE_COST, port_config.MAX_STORAGE_COST)
            assert 0. < port_config.MIN_STORAGE_COST < port_config.MAX_STORAGE_COST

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
            assert 0 < config.vessel_config.MIN_TEU_SIZE < config.vessel_config.MAX_TEU_SIZE
            self.speed_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_SPEED, vessel_config.MAX_SPEED)
            assert 0. < vessel_config.MIN_SPEED < vessel_config.MAX_SPEED
            self.shift_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_SHIFT, vessel_config.MAX_SHIFT)
            self.wait_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_WAIT, vessel_config.MAX_WAIT)
            assert 0. < vessel_config.MIN_WAIT < vessel_config.MAX_WAIT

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

    class NonstationaryContainer:
        """Accounts for drift-related randomness.

        Attributes:
            range_min: Minimal value of the response coefficient.
            range_max: Maximal value of the response coefficient.
            apply_uncertainty: If true, nonstationarity is applied. If false, no nonstationarity.
            sample: The sample trajectory of drift process. Generated once, used on demand.
            sample_min: Minimal value in drift sample.
            sample_max: Maximal value in drift sample.
            sample_range: Difference betweeen minimal and maximal values in sample.
       """
        def __init__(self, config: GenerationConfig) -> None:
            """ Initialization method.

            Args:
                config: Configuration for data generation.
            """
            config_mod: GenerationConfig.NonstationaryConfig = config.nonstationary_config
            self.range_min: float = config_mod.RANGE_MIN
            self.range_max: float = config_mod.RANGE_MAX
            assert self.range_min <= 1 <= self.range_max

            self.sample: Optional[Union[List[float], numpy.array]] = None
            self.apply_uncertainty: bool = False
            self.sample_min: Optional[float] = None
            self.sample_max: Optional[float] = None
            self.sample_range: Optional[float] = None

        def _init_sample(self, config: GenerationConfig) -> None:
            """ Initializes drift sample and parameters.

            Args:
                config: Data generation configuration.
            """
            config_mod: GenerationConfig.NonstationaryConfig = config.nonstationary_config
            assert config_mod.USE_BROWNIAN_MOTION in [0, 1]
            assert config_mod.USE_AUTOREGRESSIVE in [0, 1]

            self.apply_uncertainty = (config_mod.USE_BROWNIAN_MOTION + config_mod.USE_AUTOREGRESSIVE > 0)

            if config_mod.USE_BROWNIAN_MOTION == 1:
                self._init_brownian(config)

            if config_mod.USE_AUTOREGRESSIVE == 1:
                self._init_autoreg(config)

            if self.apply_uncertainty:
                self.sample /= (config_mod.USE_BROWNIAN_MOTION + config_mod.USE_AUTOREGRESSIVE)
                self.sample_max = max(self.sample)
                self.sample_min = min(self.sample)
                self.sample_range = self.sample_max - self.sample_min

        def _init_brownian(self, config: GenerationConfig) -> None:
            """ Initializes Brownian Motion drift.

            Args:
                config: Data generation configuration.
            """
            config_mod: GenerationConfig.NonstationaryConfig = config.nonstationary_config
            time_interval: int = config.event_config.TIME_MAX + 1
            if config_mod.USE_BROWNIAN_MOTION == 1:
                brownian_motion: BrownianMotion = BrownianMotion(
                    drift=config_mod.BROWNIAN_DRIFT, scale=config_mod.BROWNIAN_SCALE)
                time_points: List[int] = list(range(time_interval))
                brownian_sample: Union[List[float], numpy.array] = brownian_motion.sample_at(time_points)
                self.sample = brownian_sample if self.sample is None else brownian_sample + self.sample

        def _init_autoreg(self, config: GenerationConfig) -> None:
            """ Initializes Autoregressive drift.

            Args:
                config: Data generation configuration.
            """
            config_mod: GenerationConfig.NonstationaryConfig = config.nonstationary_config
            time_interval: int = config.event_config.TIME_MAX + 1
            if config_mod.USE_AUTOREGRESSIVE == 1:
                arma: ArmaProcess = ArmaProcess(
                    ar=[config_mod.AUTOREGRESSIVE_AR], ma=[config_mod.AUTOREGRESSIVE_MA], nobs=20)
                autoreg_sample: Union[List[float], numpy.array] = arma.generate_sample(time_interval)
                self.sample = autoreg_sample if self.sample is None else autoreg_sample + self.sample

        def get_coefficient(self, time_point: float) -> float:
            """ Computes nonstationarity coefficient based on sample.

            Args:
                time_point: Real time of pricing event. After rounding, becomes the
                    point index in sample.

            Returns:
                Multiplying coefficient.
            """
            converted_coeff: float = 1.0
            eps_range = 1e-3
            if self.apply_uncertainty and abs(self.sample_range) > eps_range:
                time_index: int = round(time_point)
                time_value: float = self.sample[time_index]
                relative_value: float = (time_value - self.sample_min) / self.sample_range
                converted_coeff: float = self.range_min + relative_value * (self.range_max - self.range_min)
                assert self.range_max + eps_range >= converted_coeff >= self.range_min - eps_range
            return converted_coeff

    class ShockContainer:
        """ Accounts for demand shocks generation.

        Attributes:
            n_shock_events: The number of shocks to apply.
            scale_rv: Random variable to generate shock scale.
            count_rv: Random variable to generate the number of places to shock.
        """
        def __init__(self, config: GenerationConfig) -> None:
            """ Initialization method.

            Args:
                config: Configuration for data generation.
            """
            shock_config: GenerationConfig.ShockConfig = config.shock_config
            self.n_shock_events: int = shock_config.N_SHOCK_EVENTS
            self.scale_rv: RandomVariable = RandomBuilder.create_uniform_continuous(
                shock_config.SHOCK_IMPACT_MIN, shock_config.SHOCK_IMPACT_MAX)
            self.count_rv: RandomVariable = RandomBuilder.create_uniform_discrete(
                shock_config.SHOCK_PLACES_MIN, shock_config.SHOCK_PLACES_MAX)

        def generate_place_count(self) -> int:
            """ Generates the number of places to shock.

            Returns:
                The number of places to shock.
            """
            return self.count_rv.generate()

        def generate_shock_scale(self) -> float:
            """ Generates the shock scale.

            Returns:
                The shock scale.
            """
            return self.scale_rv.generate()

# Logic section for RandomContainer.

    def __init__(self, config: GenerationConfig) -> None:
        """  Initialization method.

        Args:
            config: Configuration for data generation.
        """
        self.geometry_rv_container: RandomContainer.GeometryRVContainer = self.GeometryRVContainer(config)
        self.port_rv_container: RandomContainer.PortRVContainer = self.PortRVContainer(config)
        self.vessel_rv_container: RandomContainer.VesselRVContainer = self.VesselRVContainer(config)
        self.economic_rv_container: RandomContainer.EconomyRVContainer = self.EconomyRVContainer(config)
        self.nonstationary_rv_container: RandomContainer.NonstationaryContainer = self.NonstationaryContainer(config)
        self.shock_rv_container: RandomContainer.ShockContainer = self.ShockContainer(config)
