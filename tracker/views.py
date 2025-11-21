from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from datetime import date, timedelta
import csv
from django.http import HttpResponse
import json
from .forms import SignUpForm, ExpenseForm
# IMPORTANT: Ensure tracker/models.py and tracker/forms.py exist and are correct
from .models import Expense
from .forms import SignUpForm


# --- 1. SMART CATEGORY PREDICTION LOGIC ---

CATEGORY_KEYWORDS = {
    'Food': ['pizza', 'coffee', 'groceries', 'restaurant', 'burger'],
    'Travel': ['uber', 'bus', 'train', 'flight', 'cab', 'metro'],
    'Shopping': ['amazon', 'store', 'clothes', 'online', 'mall'],
    'Utilities': ['electricity', 'water', 'internet', 'rent', 'gas'],
    'Entertainment': ['movie', 'concert', 'game', 'netflix'],
}

def predict_category(description):
    """Predicts category based on keywords in the description."""
    desc_lower = description.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in desc_lower:
                return category
    return 'Uncategorized'


# --- 2. AUTHENTICATION VIEW (Signup) ---

def signup(request):
    """Handles user signup using the custom form."""
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Redirect to login page after successful signup
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('login')
    else:
        form = SignUpForm()
    
    return render(request, 'registration/signup.html', {'form': form})


# --- 3. CRUD VIEWS (Create, Update, Delete) ---

class ExpenseCreateView(LoginRequiredMixin, CreateView):
    """Allows users to log expenses."""
    model = Expense
    # REPLACE fields = ['description', 'amount', 'date', 'notes'] 
    form_class = ExpenseForm # <--- USE THE NEW FORM HERE
    template_name = 'tracker/add_expense.html'
    success_url = reverse_lazy('expense_list')

    def form_valid(self, form):
        # Associate the expense with the logged-in user
        form.instance.user = self.request.user
        # Smart Category Prediction
        form.instance.category = predict_category(form.instance.description)
        
        return super().form_valid(form)

class ExpenseUpdateView(LoginRequiredMixin, UpdateView):
    """Allows users to edit existing entries."""
    model = Expense
    fields = ['description', 'amount', 'date', 'category', 'notes'] 
    template_name = 'tracker/edit_expense.html'
    success_url = reverse_lazy('expense_list')

    def get_queryset(self):
        # Ensure only the owner can edit the expense
        return self.model.objects.filter(user=self.request.user)

class ExpenseDeleteView(LoginRequiredMixin, DeleteView):
    """Allows users to delete entries."""
    model = Expense
    template_name = 'tracker/delete_expense.html'
    success_url = reverse_lazy('expense_list')
    
    def get_queryset(self):
        # Ensure only the owner can delete the expense
        return self.model.objects.filter(user=self.request.user)


# --- 4. LIST/FILTER VIEW (Dashboard) ---

class ExpenseListView(LoginRequiredMixin, ListView):
    """
    Displays the user's expenses, allowing date-wise filtering and visualization data.
    """
    model = Expense
    context_object_name = 'expenses'
    template_name = 'tracker/expense_list.html'

    def get_queryset(self):
        # Data Isolation
        queryset = Expense.objects.filter(user=self.request.user).order_by('-date')

        # Date-wise Filtering logic
        filter_type = self.request.GET.get('filter', 'all')
        today = date.today()

        if filter_type == 'today':
            queryset = queryset.filter(date=today)
        elif filter_type == 'week':
            start_of_week = today - timedelta(days=today.weekday())
            queryset = queryset.filter(date__gte=start_of_week)
        elif filter_type == 'month':
            queryset = queryset.filter(date__year=today.year, date__month=today.month)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        filtered_expenses = self.get_queryset()

        # Calculate total expenses for the filtered period
        total_sum = filtered_expenses.aggregate(Sum('amount'))['amount__sum']
        context['total_expenses'] = total_sum if total_sum is not None else 0.00
        
        # Prepare visualization data
        category_summary = filtered_expenses.values('category').annotate(total=Sum('amount')).order_by('-total')
        
        # 2. Prepare data for Chart.js
        # Labels are the category names (e.g., 'Food', 'Travel')
        chart_labels = [item['category'] for item in category_summary]
        
        # Data points are the total amounts. CRITICAL: Cast to float() for JSON
        chart_data = [float(item['total']) for item in category_summary]
        
        # 3. Serialize to JSON and add to context
        # The json.dumps() and |safe filter in the template handles safe transport
        context['chart_labels'] = json.dumps(chart_labels)
        context['chart_data'] = json.dumps(chart_data)
        
        # -----------------------------------------------------------------

        return context
# --- 5. ADDITIONAL FEATURE: DOWNLOAD REPORT ---

@login_required
def download_report_csv(request):
    """Allows users to export their expense records into a CSV file."""
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="expense_report.csv"'
    
    # Query user-specific data
    expenses = Expense.objects.filter(user=request.user).order_by('date')
    
    writer = csv.writer(response)
    
    # Write the header row
    writer.writerow(['Date', 'Description', 'Amount', 'Category', 'Notes'])
    
    # Write data rows
    for expense in expenses:
        writer.writerow([
            expense.date.isoformat(), 
            expense.description, 
            str(expense.amount), 
            expense.category, 
            expense.notes if expense.notes else ''
        ])
    
    return response