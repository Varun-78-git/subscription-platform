from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import json

def home(request):
    current_plan = request.session.get('plan', 'Free')
    return render(request, 'home.html', {'current_plan': current_plan})

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            request.session['plan'] = 'Free'
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if 'plan' not in request.session:
                request.session['plan'] = 'Free'
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def dashboard(request):
    plan = request.session.get('plan', 'Free')
    return render(request, 'dashboard.html', {'plan': plan})

@login_required
def checkout(request, plan):
    prices = {'Basic': 19, 'Premium': 49}
    if plan not in prices:
        return redirect('home')
    return render(request, 'checkout.html', {
        'plan': plan, 
        'price': prices[plan],
        'paypal_client_id': 'test' # In production, use settings.PAYPAL_CLIENT_ID
    })

@login_required
def payment_success(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        plan = data.get('plan')
        request.session['plan'] = plan
        return JsonResponse({'status': 'success'})
    return redirect('home')
