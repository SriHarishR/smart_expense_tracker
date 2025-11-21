from django.db import models
from django.contrib.auth.models import User

# The User model is imported for user-specific data isolation[cite: 6, 23].

class Expense(models.Model):
    # Foreign key to link each expense to a specific user
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    # Core expense details [cite: 25]
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()
    notes = models.TextField(blank=True, null=True) # Optional notes [cite: 25]

    # Category field for the smart prediction feature [cite: 27]
    category = models.CharField(max_length=50, default='Uncategorized')

    def __str__(self):
        return f'{self.description} - {self.amount}'