from django.db import models

class Medicine(models.Model):
    CATEGORY_CHOICES = [
        ('tablets', 'Tablets'),
        ('capsules', 'Capsules'),
        ('syrup', 'Syrup'),
        ('injections', 'Injections'),
        ('inhalers', 'Inhalers'),
        ('topical', 'Topical (Creams/Ointments)'),
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    manufacturer = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='medicines/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    @property
    def total_stock(self):
        """Calculates total quantity across all active/valid batches of this medicine"""
        return self.stocks.aggregate(total=models.Sum('quantity'))['total'] or 0


class Stock(models.Model):
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name='stocks')
    quantity = models.PositiveIntegerField(default=0)
    batch_number = models.CharField(max_length=100)
    expiry_date = models.DateField()
    manufacturing_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.medicine.name} - Batch {self.batch_number} ({self.quantity} units)"

    @property
    def is_expired(self):
        from datetime import date
        return self.expiry_date < date.today()

    @property
    def days_to_expiry(self):
        from datetime import date
        delta = self.expiry_date - date.today()
        return delta.days

    @property
    def status(self):
        """Returns the status of the stock based on current date and quantity"""
        from datetime import date
        today = date.today()
        if self.expiry_date < today:
            return 'expired'
        elif (self.expiry_date - today).days <= 90:
            return 'expiring_soon'
        elif self.quantity <= 10:
            return 'low_stock'
        else:
            return 'active'

