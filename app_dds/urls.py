from django.urls import path
from . import views

urlpatterns = [
    path('', views.transaction_list, name='transaction_list'),
    path('create/', views.transaction_create, name='transaction_create'),
    path('edit/<int:pk>/', views.transaction_edit, name='transaction_edit'),
    path('delete/<int:pk>/', views.transaction_delete, name='transaction_delete'),
    path('ajax/load-categories/', views.load_categories, name='load_categories'),
    path('ajax/load-subcategories/', views.load_subcategories, name='load_subcategories'),
    path('dictionaries/<str:model_name>/', views.dict_list, name='dict_list'),
    path('dictionaries/<str:model_name>/edit/<int:pk>/ajax/', views.dict_edit_ajax, name='dict_edit_ajax'),
    path('dictionaries/<str:model_name>/delete/<int:pk>/', views.dict_delete, name='dict_delete'),
    path('dictionaries/', views.dict_index, name='dict_index'),
    path('dictionaries/<str:model_name>/create/ajax/', views.dict_create_ajax, name='dict_create_ajax'),
]
