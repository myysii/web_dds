from django.db import models
from django.utils import timezone

# Модель статуса
class Status(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Статус")

    class Meta:
        verbose_name = "Статус"
        verbose_name_plural = "Статусы"

    def __str__(self):
        return self.name

# Модель типов
class Type(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Тип")

    class Meta:
        verbose_name = "Тип"
        verbose_name_plural = "Типы"

    def __str__(self):
        return self.name

# Модель категорий
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Категория")
    transaction_type = models.ForeignKey(Type, on_delete=models.CASCADE, related_name='categories', verbose_name="Тип")

    class Meta:
        unique_together = ('name', 'transaction_type')
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return f"{self.name} ({self.transaction_type.name})"

# Модель подкатегорий
class SubCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Подкатегория")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories', verbose_name="Категория")

    class Meta:
        unique_together = ('name', 'category')
        verbose_name = "Подкатегория"
        verbose_name_plural = "Подкатегории"

    def __str__(self):
        return f"{self.name} ({self.category.name})"

# Модель операций
class Transaction(models.Model):
    date = models.DateTimeField(default=timezone.now())  # дата из задания (с возможностью ручного указания)
    status = models.ForeignKey(Status, on_delete=models.PROTECT)
    transaction_type = models.ForeignKey(Type, on_delete=models.PROTECT, verbose_name="Тип")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name="Категория")
    subcategory = models.ForeignKey(SubCategory, on_delete=models.PROTECT)
    amount = models.DecimalField(decimal_places=2, max_digits=12)  # суммы в рублях
    comment = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Операция"
        verbose_name_plural = "Операции"

    def save(self, *args, **kwargs):
        # Валидация бизнес-правил:
        # подкатегория должна быть из выбранной категории
        if self.subcategory.category != self.category:
            raise ValueError("Подкатегория не относится к выбранной категории")
        # категория должна относиться к типу
        if self.category.transaction_type != self.transaction_type:
            raise ValueError("Категория не относится к выбранному типу")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.date} - {self.status} - {self.transaction_type} - {self.amount} р."
