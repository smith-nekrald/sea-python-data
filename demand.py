""" Implements entities that correspond to demand generation.
Demand is a stochastic function of price,
which becomes random variable when price is fixed.

Entry point is demand_factory_method, which generates demand
based on the DemandType and corresponding parameters.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Union
from typing import Any

import math
from abc import ABC
from abc import abstractmethod
from enum import Enum

from random_builder import RandomBuilder
from random_variable import RandomVariable


class DemandType(Enum):
    """ Enumeration for demand types. Demands we consider can be linear or exponential."""
    exponential: str = "DemandType.exponential"
    linear: str = "DemandType.linear"


class AbstractDemand(ABC):
    """ Abstract demand class. When supplied price to the get_rv method, should
    return corresponding random variable.

    Attributes:
        type_: The type of demand. Described in the DemandType enumeration.
    """

    def __init__(self, type_: DemandType) -> None:
        """ Initializer method.

        Args:
            type_: The type of demand.
        """
        self.type_: DemandType = type_

    @abstractmethod
    def get_rv(self, price: float) -> RandomVariable:
        """ Makes random variable to sample demand.

        Args:
            price: The price to process.

        Returns:
            Random Variable to sample demand.

        Raises:
            NotImplementedError, because this is an abstract class and needs implementation.
        """
        raise NotImplementedError("Abstract Method!")


class ExponentialDemand(AbstractDemand):
    """ Exponential demand. The mean demand is calculated as
    scale * exp(-price * sensitivity). Generation is through
    creating Poisson random variable with corresponding mean.

    Attributes:
        scale: Demand scale.
        sensitivity: Demand sensitivity.
    """
    def __init__(self, scale: float, sensitivity: float) -> None:
        """ Initialization method.

        Args:
            scale: Demand scale.
            sensitivity: Demand sensitivity.
        """
        super().__init__(DemandType.exponential)
        self.scale: float = float(scale)
        self.sensitivity: float = float(sensitivity)
        assert self.sensitivity >= 0 and self.scale >= 0

    def get_rv(self, price: float) -> RandomVariable:
        """ Creates random variable that represents demand given provided price.

        Args:
            price: The price.

        Returns:
            The created random variable.
        """
        assert self.sensitivity >= 0 and self.scale >= 0
        var_lambda: float = self.scale * math.exp(-self.sensitivity * price)
        return RandomBuilder.create_poisson(var_lambda)

    def __str__(self) -> str:
        """ Creates string representation.

        Returns:
            The created string representatino.
        """
        result: str = "Demand: type = DemandType.exponential scale = {0} sensitivity = {1}".format(
            self.scale, self.sensitivity)
        return result

    def __repr__(self) -> str:
        """ Creates string representation.

        Returns:
            The created string representation.
        """
        return self.__str__()


class LinearDemand(AbstractDemand):
    """ Linear Demand. The mean demand is calculated as [additive - multiplicative * price]^{+}.
    Generation is through creating Poisson random variable with corresponding mean.

    Attributes:
        additive: The additive demand component.
        multiplicative: The multiplicative demand component.
    """

    def __init__(self, additive: float, multiplicative: float) -> None:
        """ Initializer method.

        Args:
            additive: The additive demand component.
            multiplicative: The multiplicative demand component.
        """
        super().__init__(DemandType.linear)
        self.additive: float = additive
        self.multiplicative: float = multiplicative
        assert self.multiplicative <= 0 <= self.additive

    def get_rv(self, price: float) -> RandomVariable:
        """ Creates random variable that represents demand given provided price.

        Args:
            price: The price.

        Returns:
            The created random variable.
        """
        assert self.multiplicative <= 0 <= self.additive
        var_lambda: float = self.multiplicative * price + self.additive
        var_lambda = max(var_lambda, 0.)
        var_lambda = min(var_lambda, self.additive)
        return RandomBuilder.create_poisson(var_lambda)

    def __str__(self) -> str:
        """ Creates string representation.

        Returns:
            The created string representation.
        """
        result: str = "Demand: type = DemandType.linear multiplicative = {0} additive = {1}".format(
            self.multiplicative, self.additive)
        return result

    def __repr__(self) -> str:
        """ Creates string representation.

        Returns:
            The created string representation.
        """
        return self.__str__()


def demand_factory_method(demand_type: DemandType, *params: Any) -> Union[ExponentialDemand, LinearDemand]:
    """ Factory method for demand generation.

    Args:
        demand_type: The type of demand.
        *params: Other parameters to unpack.

    Returns:
        The created demand object.
    """
    if demand_type is DemandType.exponential:
        scale: float; sensitivity: float
        scale, sensitivity = params
        return ExponentialDemand(scale, sensitivity)
    elif demand_type is DemandType.linear:
        additive: float; multiplicative: float
        additive, multiplicative = params
        return LinearDemand(additive, multiplicative)
    else:
        raise ValueError("demand_type is of unrecognized type.")
