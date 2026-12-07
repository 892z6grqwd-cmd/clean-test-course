from types import SimpleNamespace

import pytest

from api.controllers import Delivery
from django_mock_queries.query import MockSet, MockModel

def test_LotsOfItems():
  #Arrange
  order = MockSet()
  order.add(MockModel(quantity=5))
  order.add(MockModel(quantity=5))
  order.add(MockModel(quantity=5))
  delivery_distance = 6
  #Act
  cost = Delivery.calculate(order,delivery_distance)
  #Assert
  assert cost == 7.5

def test_MiddleOfTheRoadItems():
  #Arrange
  order = MockSet()
  order.add(MockModel(quantity=2))
  order.add(MockModel(quantity=2))
  order.add(MockModel(quantity=2))
  delivery_distance = 4
  #Act
  cost = Delivery.calculate(order,delivery_distance)
  #Assert
  assert cost == 5

def test_LittleItems():
  #Arrange
  order = MockSet()
  order.add(MockModel(quantity=3))
  order.add(MockModel(quantity=1))
  del_dist = 2
  #Act
  cost = Delivery.calculate(order, del_dist)
  #Assert
  assert cost == 2.50


@pytest.mark.parametrize(
    ("quantities", "distance", "expected_cost"),
    [
        pytest.param((), 6, 2.50, id="empty-order"),
        # Keep one input above the cutoff to isolate the other input's boundary.
        pytest.param((2, 3), 3.1, 2.50, id="exactly-five-items"),
        pytest.param((2, 4), 3, 2.50, id="exactly-three-distance"),
        pytest.param((2, 4), 3.1, 5.00, id="just-above-middle-cutoffs"),
        pytest.param((4, 6), 5.1, 5.00, id="exactly-ten-items"),
        pytest.param((4, 7), 5, 5.00, id="exactly-five-distance"),
        pytest.param((4, 7), 5.1, 7.50, id="just-above-high-cutoffs"),
    ],
)
def test_delivery_cost_boundaries(quantities, distance, expected_cost):
    # Separate order lines ensure the fee uses total quantity, not line count.
    order = [SimpleNamespace(quantity=quantity) for quantity in quantities]

    assert Delivery.calculate(order, distance) == expected_cost
