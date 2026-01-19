# orders/models.py
from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.urls import reverse

class OrderStatus:
    CREATED = "CREATED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    COMPLETED = "COMPLETED"
    MISSED = "MISSED"
    LATE = "LATE"

    CHOICES = [
        (CREATED, "Created"),
        (ACCEPTED, "Accepted"),
        (REJECTED, "Rejected"),
        (COMPLETED, "Completed"),
        (MISSED, "Missed"),
        (LATE, "Late"),
    ]

class Table(models.Model):
    number = models.IntegerField()

    def __str__(self):
        return str(self.number)
    @property
    def get_absolute_url(self):
        return reverse('table_view', args=[self.id])

class Drink(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class DrinkType(models.Model):
    drink = models.ForeignKey(Drink, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.drink.name} - {self.name}"

class Order(models.Model):
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    drink_type = models.ForeignKey(DrinkType, on_delete=models.CASCADE)
    created_at = models.DateTimeField(default=timezone.now)
    accepted_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=OrderStatus.CHOICES, default=OrderStatus.CREATED)

    def update_status(self):
        now = timezone.now()
        if self.status == OrderStatus.CREATED:
            if self.created_at + timedelta(minutes=10) < now:
                self.status = OrderStatus.MISSED
        elif self.status == OrderStatus.ACCEPTED:
            if self.accepted_at + timedelta(minutes=15) < now:
                self.status = OrderStatus.LATE
    def accept(self):
        if self.status == OrderStatus.CREATED:
            self.status = OrderStatus.ACCEPTED
            self.accepted_at = timezone.now()
            self.save(update_fields=["status", "accepted_at"])

    def reject(self):
        if self.status == OrderStatus.CREATED:
            self.status = OrderStatus.REJECTED
            self.save(update_fields=["status"])

    def complete(self):
        if self.status == OrderStatus.ACCEPTED:
            self.status = OrderStatus.COMPLETED
            self.completed_at = timezone.now()
            self.save(update_fields=["status", "completed_at"])
