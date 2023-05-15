""" Implements builder class for Random Variables. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Any

from random_variable import RandomVariable
from random_variable import PoissonDistribution
from random_variable import NormalDistribution
from random_variable import ConstantDistribution
from random_variable import UniformContinuousDistribution
from random_variable import UniformDiscreteDistribution
from random_variable import BinomialDistribution


class RandomBuilder:
    """ Builder class for Random Variable."""

    @staticmethod
    def create_poisson(var_lambda: float) -> RandomVariable:
        """ Creates Poisson random variable with mean var_lambda.

        Args:
            var_lambda: The mean of Poisson random variable.

        Returns:
            The created Poission Random Variable.
        """
        return PoissonDistribution(var_lambda)

    @staticmethod
    def create_gaussian(var_mean: float, var_std: float) -> RandomVariable:
        """ Creates Gaussian random variable with mean var_mean and standard deviation var_std.

        Args:
            var_mean: The mean of Normal distribution.
            var_std: The deviation of Normal distribution.

        Returns:
            The created Normal Random Variable.
        """
        return NormalDistribution(var_mean, var_std)

    @staticmethod
    def create_constant(var_constant: Any) -> RandomVariable:
        """ Creates random variable object that behaves like contsant, i.e. generates
        the same constant.

        Args:
            var_constant: The constant to generate for random variable.

        Returns:
            The created random variable.
        """
        return ConstantDistribution(var_constant)

    @staticmethod
    def create_uniform_continuous(var_from: float, var_to: float) -> RandomVariable:
        """ Creates uniform continuous random variable that generates uniformly in range [var_from, var_to].

        Args:
            var_from: Left bound of generating range.
            var_to: Right bound of generating range.

        Returns:
            The created random variable.
        """
        return UniformContinuousDistribution(var_from, var_to)

    @staticmethod
    def create_uniform_discrete(var_from: int, var_to: int) -> RandomVariable:
        """ Creates uniform discrete random variable that generates uniformly in range [var_from, var_to].

        Args:
            var_from: Left bound of generating range.
            var_to: Right bound of generating range.

        Returns:
            The created random variable.
        """
        return UniformDiscreteDistribution(var_from, var_to)

    @staticmethod
    def create_binomial(throw_count: int, success_proba: float) -> RandomVariable:
        """ Creates Binomial random variable that generates throw_count throws with success probability success_proba.

        Args:
            throw_count: The number of coin experiments.
            success_proba: The probability of success.

        Returns:
            The created binomial random variable.
        """
        return BinomialDistribution(throw_count, success_proba)

    @staticmethod
    def create_bernoulli(success_proba: float) -> RandomVariable:
        """ Creates Bernoulli random variable.

        Args:
            success_proba: The success probability.

        Returns:
            The created Bernoulli random variable.
        """
        return BinomialDistribution(1, success_proba)
