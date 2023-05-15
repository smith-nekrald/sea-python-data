""" Implements ShowRate -- entity to manage how clients arrive after they have booked. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from random_builder import RandomBuilder
from random_variable import RandomVariable


class ShowRate:
    """ Entity to manage how clients show after they booked.

    Attributes:
        estimated_proba: The estimated probability that each client from some category shows.
    """
    def __init__(self, estimated_proba: float) -> None:
        """ Initialization method.

        Args:
            estimated_proba: The estimated probability that each client from some category shows.
        """
        self.estimated_proba: float = estimated_proba

    def get_show_rv(self, full_count: int) -> RandomVariable:
        """ Builds show random variable.

        Args:
            full_count: The total amount of clients (from some category) who have booked.

        Returns:
            Random variable sampling the amount of clients that show.
        """
        return RandomBuilder.create_binomial(full_count, self.estimated_proba)

    def __str__(self) -> str:
        """ String representation of the inner attributes.

        Returns:
            Created string.
        """
        return "ShowRate: type = binomial proba = {0}".format(self.estimated_proba)

    def __repr__(self) -> str:
        """ String representation of the inner attributes.

        Returns:
            Created string.
        """
        return self.__str__()
