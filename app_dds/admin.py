from django.contrib import admin
from .models import Status, Type, Category, SubCategory, Transaction

class SubCategoryInline(admin.TabularInline):
    model = SubCategory
    extra = 1

class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'transaction_type')
    inlines = [SubCategoryInline]

class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'status', 'transaction_type', 'category', 'subcategory', 'amount', 'comment')
    list_filter = ('status', 'transaction_type', 'category', 'subcategory', 'date')
    search_fields = ('comment',)
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        # Фильтруем подкатегории согласно выбранной категории
        if db_field.name == "subcategory":
            category_id = None
            # Получение категории из GET параметров
            if request is not None:
                category_id = request.GET.get('category') or request.GET.get('category__id__exact')
            # Если категория выбрана, фильтруем подкатегории
            if category_id:
                kwargs["queryset"] = SubCategory.objects.filter(category_id=category_id)
            # Иначе оставим пустым:
            else:
                kwargs["queryset"] = SubCategory.objects.none()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

admin.site.register(Status)
admin.site.register(Type)
admin.site.register(Category, CategoryAdmin)
admin.site.register(SubCategory)
admin.site.register(Transaction, TransactionAdmin)