""" Implements common interface for random variables used for data generation. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Union
from typing import Any

from abc import ABC
from abc import abstractmethod

import numpy as np


class RandomVariable(ABC):
    """ Interface for random variable. Each random variable is expected to
    provide mean and variance when requested. Also, each random variable
    is expected to sample when called via the function generate.
    """

    @abstractmethod
    def mean(self) -> float:
        """ Interface for getting random variable mean.

        Returns:
            The expected value.

        Raises:
            NotImplementedError, since this is an abstract method.
        """
        raise NotImplementedError("Abstract method.")

    @abstractmethod
    def generate(self) -> Any:
        """ Interface for sampling.

        Returns:
            The sampled value.

        Raises:
            NotImplementedError, since this is an abstract method.
        """
        raise NotImplementedError("Abstract method.")

    @abstractmethod
    def variance(self) -> float:
        """ Interface for getting variance.

        Returns:
            The random variable variance.

        Raises:
            NotImplementedError, since this is an abstract method.
        """
        raise NotImplementedError("Abstract method.")


class PoissonDistribution(RandomVariable):
    """ Random variable according to Poisson distribution.

    Attributes:
         lambda_: The distribution parameters.
    """

    def __init__(self, var_lambda: float) -> None:
        """ Initializer method.

        Args:
            var_lambda: The parameter of Poisson distribution.
        """
        super().__init__()
        self.lambda_: float = var_lambda

    def mean(self) -> float:
        """ Computes mean value of the distribution.

        Returns:
            The computed mean value.
        """
        return self.lambda_

    def generate(self) -> int:
        """ Samples random variable realization.

        Returns:
            The sampled realization.
        """
        return np.random.poisson(self.lambda_)

    def variance(self) -> float:
        """ Computes distribution variance.

        Returns: The computed variance.
        """
        return self.lambda_


class NormalDistribution(RandomVariable):
    """ Random Variable with Normal Distribution.

    Attributes:
        mean_: The mean value.
        std: The standard deviation.
    """
    def __init__(self, var_mean: float, var_std: float) -> None:
        """ Initializer method.

        Args:
            var_mean: Mean of random variable.
            var_std: Standard deviation of random variable.
        """
        super().__init__()
        self.mean_: float = var_mean
        self.std: float = var_std

    def mean(self) -> float:
        """ Computes mean value of the distribution.

        Returns:
            The computed mean value.
        """
        return self.mean_

    def generate(self) -> float:
        """ Samples random variable realization.

        Returns:
            The sampled realization.
        """
        return np.random.normal(self.mean_, self.std)

    def variance(self) -> float:
        """ Computes distribution variance.

        Returns: The computed variance.
        """
        return self.std ** 2


class UniformContinuousDistribution(RandomVariable):
    """ Random variable according to uniform continuous distribution.

    Attributes:
        from_: Left bound for distribution range.
        to: Right bound for distribution range.
    """

    def __init__(self, var_from: float, var_to: float) -> None:
        """ Initializer method.

        Args:
            var_from:  Left bound for distribution range.
            var_to: Right bound for distribution range.
        """
        super().__init__()
        self.from_: float = var_from
        self.to: float = var_to

    def mean(self) -> float:
        """ Computes mean value of the distribution.

        Returns:
            The computed mean value.
        """
        return (self.from_ + self.to) / 2.

    def generate(self) -> float:
        """ Samples random variable realization.

        Returns:
            The sampled realization.
        """
        return np.random.uniform(self.from_, self.to)

    def variance(self) -> float:
        """ Computes distribution variance.

        Returns: The computed variance.
        """
        return 1. / 12. * ((self.to - self.from_) ** 2)


class UniformDiscreteDistribution(RandomVariable):
    """ Random variable implementing Uniform Discrete Distribution.

    Attributes:
         var_from: Left range bound.
         var_to: Right range bound.
    """

    def __init__(self, var_from: int, var_to: int) -> None:
        """ Initializer method.

        Args:
            var_from: Left range bound.
            var_to: Right range bound.
        """
        super().__init__()
        self.from_: int = var_from
        self.to: int = var_to

    def mean(self) -> float:
        """ Computes mean value of the distribution.

        Returns:
            The computed mean value.
        """
        return (self.from_ + self.to) / 2.

    def generate(self) -> int:
        """ Samples random variable realization.

        Returns:
            The sampled realization.
        """
        return np.random.randint(self.from_, self.to + 1)

    def variance(self) -> float:
        """ Computes distribution variance.

        Returns: The computed variance.
        """
        return ((self.to - self.from_ + 1)**2 - 1) / 12.


class ConstantDistribution(RandomVariable):
    """ Random Variable representing Constant Distribution.
    No randomness at all.

    Attributes:
        val: The constant value.
    """

    def __init__(self, var_constant: Any) -> None:
        """ Initializer method.

        Args:
            var_constant: The value of the constant.
        """
        super().__init__()
        self.val: Any = var_constant

    def mean(self) -> float:
        """ Computes mean value of the distribution.

        Returns:
            The computed mean value.
        """
        return float(self.val)

    def generate(self) -> Any:
        """ Samples random variable realization.

        Returns:
            The sampled realization.
        """
        return self.val

    def variance(self) -> float:
        """ Computes distribution variance.

        Returns: The computed variance.
        """
        return 0.


class BinomialDistribution(RandomVariable):
    """ Random Variable representing Binomial Distribution.

    Attributes:
        throw_count: The number of coin flips.
        proba: The success probability.
    """

    def __init__(self, throw_count: int, proba: float) -> None:
        """ Initializer method.

        Args:
            throw_count: The number of coin flips.
            proba: The success probability.
        """
        super().__init__()
        self.throw_count: int = throw_count
        self.proba: float = proba

    def mean(self) -> float:
        """ Computes mean value of the distribution.

        Returns:
            The computed mean value.
        """
        return self.throw_count * self.proba

    def generate(self) -> int:
        """ Samples random variable realization.

        Returns:
            The sampled realization.
        """
        return np.random.binomial(self.throw_count, self.proba)

    def variance(self) -> float:
        """ Computes distribution variance.

        Returns: The computed variance.
        """
        return self.throw_count * self.proba * (1. - self.proba)

    def __str__(self) -> str:
        """ Creates human-readable string export.

        Returns:
            The created string.
        """
        return f"RandomVariable: type = binomial count = {self.throw_count} proba = {self.proba}"

    def __repr__(self) -> str:
        """ Creates human-readable string export.

        Returns:
            The created string.
        """
        return self.__str__()


RandomType: Any = Union[RandomVariable, BinomialDistribution, PoissonDistribution, NormalDistribution,
                        UniformContinuousDistribution, UniformDiscreteDistribution, ConstantDistribution]
