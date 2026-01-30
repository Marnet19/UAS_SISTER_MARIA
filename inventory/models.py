from django.db import models
from django.contrib.auth.models import User


# model Supplier
class Supplier(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    contact = models.CharField(max_length=50)

    def __str__(self):
        return self.name


# model CareInstruction
class CareInstruction(models.Model):
    treatment_type = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.treatment_type} ({self.frequency})"


# model Plant
class Plant(models.Model):
    scientific_name = models.CharField(max_length=100)
    popular_name = models.CharField(max_length=100)
    stock = models.IntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        related_name='plants'
    )
    care_instructions = models.ManyToManyField(
        CareInstruction,
        related_name='plants'
    )

    def __str__(self):
        return self.popular_name


# model Transaksi
class Transaksi(models.Model):
    STATUS_CHOICES = [
        ('DIPINJAM', 'DIPINJAM / TERJUAL'),
        ('KEMBALI', 'DIKEMBALIKAN / RESTOCK'),
    ]

    plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE,
        related_name='transaksi'
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tanggal_transaksi = models.DateTimeField(auto_now_add=True)
    tanggal_kembali = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='DIPINJAM'
    )

    def __str__(self):
        return f"{self.user.username} - {self.plant.popular_name}"
