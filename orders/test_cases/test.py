from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from ..models import Table, Drink, DrinkType, Order, OrderStatus

class OrderStatusTestCase(TestCase):
    def setUp(self):
        self.table = Table.objects.create(number=1)
        self.drink = Drink.objects.create(name="Tea")
        self.drink_type = DrinkType.objects.create(drink=self.drink, name="Green")

    def test_missed_order(self):
        past_time = timezone.now() - timedelta(minutes=11)
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, created_at=past_time)
        order.update_status()
        self.assertEqual(order.status, OrderStatus.MISSED)

    def test_not_missed_order(self):
        past_time = timezone.now() - timedelta(minutes=5)
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, created_at=past_time)
        order.update_status()
        self.assertEqual(order.status, OrderStatus.CREATED)

    def test_late_order(self):
        past_time = timezone.now() - timedelta(minutes=16)
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, status=OrderStatus.ACCEPTED, accepted_at=past_time)
        order.update_status()
        self.assertEqual(order.status, OrderStatus.LATE)

    def test_not_late_order(self):

        past_time = timezone.now() - timedelta(minutes=10)
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, status=OrderStatus.ACCEPTED, accepted_at=past_time)
        order.update_status()
        self.assertEqual(order.status, OrderStatus.ACCEPTED)

    def test_rejected_order_cannot_change(self):
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, status=OrderStatus.REJECTED)
        order.update_status()
        self.assertEqual(order.status, OrderStatus.REJECTED)

    def test_completed_order_cannot_change(self):
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, status=OrderStatus.COMPLETED)
        order.update_status()
        self.assertEqual(order.status, OrderStatus.COMPLETED)
    def test_accept_order_changes_status(self):
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, status=OrderStatus.CREATED)
        order.accept()  # assuming you have a model method to accept
        self.assertEqual(order.status, OrderStatus.ACCEPTED)

    def test_reject_order_changes_status(self):
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, status=OrderStatus.CREATED)
        order.reject()  # assuming a reject method
        self.assertEqual(order.status, OrderStatus.REJECTED)

    def test_complete_accepted_order(self):
        order = Order.objects.create(table=self.table, drink_type=self.drink_type, status=OrderStatus.ACCEPTED)
        order.complete()  # assuming a complete method
        self.assertEqual(order.status, OrderStatus.COMPLETED)

