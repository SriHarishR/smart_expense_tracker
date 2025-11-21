# tracker/urls.py

from django.urls import path
from .views import (
    signup, 
    ExpenseListView, 
    ExpenseCreateView, 
    ExpenseUpdateView, 
    ExpenseDeleteView, 
    # Must match the function name exactly in views.py
    download_report_csv 
)

urlpatterns = [
    # --- Authentication URL ---
    path('signup/', signup, name='signup'),
    
    # --- CRUD Operations ---
    path('', ExpenseListView.as_view(), name='expense_list'),
    path('add/', ExpenseCreateView.as_view(), name='add_expense'),
    path('edit/<int:pk>/', ExpenseUpdateView.as_view(), name='edit_expense'),
    path('delete/<int:pk>/', ExpenseDeleteView.as_view(), name='delete_expense'),
    
    # --- Additional Feature ---
    path('report/csv/', download_report_csv, name='download_report_csv'),
]