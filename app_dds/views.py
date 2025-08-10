from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.db.models import Q
from .models import Transaction, Status, Type, Category, SubCategory
from .forms import StatusForm, TypeForm, CategoryForm, SubCategoryForm, TransactionForm
from django.http import JsonResponse, HttpResponseBadRequest
from django.template.loader import render_to_string

# Список записей ДДС с фильтрацией
def transaction_list(request):
    # Фильтры
    transactions = Transaction.objects.all().order_by('-date')
    q_date_start = request.GET.get('date_start')
    q_date_end = request.GET.get('date_end')
    q_status = request.GET.get('status')
    q_type = request.GET.get('transaction_type')
    q_category = request.GET.get('category')
    q_subcategory = request.GET.get('subcategory')

    if q_date_start:
        transactions = transactions.filter(date__gte=q_date_start)
    if q_date_end:
        transactions = transactions.filter(date__lte=q_date_end)
    if q_status:
        transactions = transactions.filter(status_id=q_status)
    if q_type:
        transactions = transactions.filter(transaction_type_id=q_type)
    if q_category:
        transactions = transactions.filter(category_id=q_category)
    if q_subcategory:
        transactions = transactions.filter(subcategory_id=q_subcategory)

    statuses = Status.objects.all()
    types = Type.objects.all()
    categories = Category.objects.all()
    subcategories = SubCategory.objects.all()

    context = {
        'transactions': transactions,
        'statuses': statuses,
        'types': types,
        'categories': categories,
        'subcategories': subcategories,
        'filters': {
            'date_start': q_date_start or '',
            'date_end': q_date_end or '',
            'status': int(q_status) if q_status else '',
            'transaction_type': int(q_type) if q_type else '',
            'category': int(q_category) if q_category else '',
            'subcategory': int(q_subcategory) if q_subcategory else '',
        }
    }
    return render(request, 'transaction_list.html', context)

# Создание записи ДДС
def transaction_create(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('transaction_list')
    else:
        form = TransactionForm()
    return render(request, 'transaction_form.html', {'form': form, 'title': 'Создать запись ДДС'})

# Редактирование записи ДДС
def transaction_edit(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            return redirect('transaction_list')
    else:
        form = TransactionForm(instance=transaction)
    return render(request, 'transaction_form.html', {'form': form, 'title': 'Редактировать запись ДДС'})

# Удаление записи ДДС
def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)
    if request.method == 'POST':
        transaction.delete()
        return redirect('transaction_list')
    return render(request, 'transaction_confirm_delete.html', {'transaction': transaction})

# AJAX для динамического получения категорий по типу
def load_categories(request):
    type_id = request.GET.get('type_id')
    if not type_id:
        return JsonResponse({'categories': []})
    categories = Category.objects.filter(transaction_type_id=type_id).order_by('name')
    data = [{'id': c.id, 'name': c.name} for c in categories]
    return JsonResponse({'categories': data})

# AJAX для динамического получения подкатегорий по категории
def load_subcategories(request):
    category_id = request.GET.get('category_id')
    if not category_id:
        return JsonResponse({'subcategories': []})
    subcategories = SubCategory.objects.filter(category_id=category_id).order_by('name')
    data = [{'id': sc.id, 'name': sc.name} for sc in subcategories]
    return JsonResponse({'subcategories': data})


# Словарь маппинга моделей и форм
DICT_MODELS = {
    'status': (Status, StatusForm, 'Статусы'),
    'type': (Type, TypeForm, 'Типы'),
    'category': (Category, CategoryForm, 'Категории'),
    'subcategory': (SubCategory, SubCategoryForm, 'Подкатегории'),
}

# Страница определённого справочника
def dict_list(request, model_name):
    if model_name not in DICT_MODELS:
        return redirect('transaction_list')
    model, _, verbose_name = DICT_MODELS[model_name]
    items = model.objects.all().order_by('id')
    context = {
        'items': items,
        'model_name': model_name,
        'verbose_name': verbose_name,
    }
    return render(request, 'dict_list.html', context)

# Страница со списком всех справочников
def dict_index(request):
    return render(request, 'dict_index.html', {
        'dict_info': {
            'status': 'Статусы',
            'type': 'Типы',
            'category': 'Категории',
            'subcategory': 'Подкатегории',
        }
    })

# Создание записи в справочнике через AJAX (форма и прием)
def dict_create_ajax(request, model_name):
    if model_name not in DICT_MODELS:
        return HttpResponseBadRequest("Неверный тип справочника")

    model, form_class, verbose_name = DICT_MODELS[model_name]

    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            form.save()
            # При успешном сохранении возвращаем успех и флаг для обновления
            return JsonResponse({'success': True})
        else:
            # Вернуть ошибки в форме
            html = render_to_string('dict_form_ajax.html', {
                'form': form,
                'verbose_name': verbose_name,
                'model_name': model_name,
            }, request=request)
            return JsonResponse({'success': False, 'html': html})
    else:
        form = form_class()
        html = render_to_string('dict_form_ajax.html', {
            'form': form,
            'verbose_name': verbose_name,
            'model_name': model_name,
        }, request=request)
        return JsonResponse({'success': True, 'html': html})

# Редактирование записи в справочнике
def dict_edit_ajax(request, model_name, pk):
    if model_name not in DICT_MODELS:
        return HttpResponseBadRequest("Неверный тип справочника")

    model, form_class, verbose_name = DICT_MODELS[model_name]
    instance = get_object_or_404(model, pk=pk)

    if request.method == 'POST':
        form = form_class(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True})
        else:
            html = render_to_string('dict_form_ajax.html', {
                'form': form,
                'verbose_name': verbose_name,
                'model_name': model_name,
            }, request=request)
            return JsonResponse({'success': False, 'html': html})
    else:
        form = form_class(instance=instance)
        html = render_to_string('dict_form_ajax.html', {
            'form': form,
            'verbose_name': verbose_name,
            'model_name': model_name,
        }, request=request)
        return JsonResponse({'success': True, 'html': html})

# Удаление записи в справочнике
def dict_delete(request, model_name, pk):
    if model_name not in DICT_MODELS:
        return redirect('dict_list')
    model, _, verbose_name = DICT_MODELS[model_name]
    instance = get_object_or_404(model, pk=pk)

    if request.method == 'POST':
        instance.delete()
        return redirect(reverse('dict_list', args=[model_name]))

    context = {
        'instance': instance,
        'model_name': model_name,
        'verbose_name': verbose_name,
    }
    return render(request, 'dict_confirm_delete.html', context)
