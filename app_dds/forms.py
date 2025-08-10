from django import forms
import datetime
from .models import Status, Type, Transaction, Category, SubCategory

class TransactionForm(forms.ModelForm):
    date = forms.DateTimeField(widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'), initial=datetime.date.today, localize=True)

    class Meta:
        model = Transaction
        fields = ['date', 'status', 'transaction_type', 'category', 'subcategory', 'amount', 'comment']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ограничим категории в соответствии с выбранным типом, если тип выбран
        if 'transaction_type' in self.data:
            try:
                type_id = int(self.data.get('transaction_type'))
                self.fields['category'].queryset = Category.objects.filter(transaction_type_id=type_id)
            except (ValueError, TypeError):
                self.fields['category'].queryset = Category.objects.none()
        elif self.instance.pk:
            self.fields['category'].queryset = Category.objects.filter(transaction_type=self.instance.transaction_type)
        else:
            self.fields['category'].queryset = Category.objects.none()

        # Ограничим подкатегории в соответствии с выбранной категорией
        if 'category' in self.data:
            try:
                category_id = int(self.data.get('category'))
                self.fields['subcategory'].queryset = SubCategory.objects.filter(category_id=category_id)
            except (ValueError, TypeError):
                self.fields['subcategory'].queryset = SubCategory.objects.none()
        elif self.instance.pk:
            self.fields['subcategory'].queryset = SubCategory.objects.filter(category=self.instance.category)
        else:
            self.fields['subcategory'].queryset = SubCategory.objects.none()

class StatusForm(forms.ModelForm):
    class Meta:
        model = Status
        fields = ['name']

class TypeForm(forms.ModelForm):
    class Meta:
        model = Type
        fields = ['name']

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'transaction_type']

class SubCategoryForm(forms.ModelForm):
    class Meta:
        model = SubCategory
        fields = ['name', 'category']