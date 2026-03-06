from django.shortcuts import render
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import redirect
from .forms import EmployeeRegistrationForm

def register_view(request):
    if request.method == 'POST':
        form = EmployeeRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            # 1. Create the User
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            
            # 2. Create the Employee Profile linked to that User
            employee = form.save(commit=False)
            employee.user = user
            employee.save()
            
            messages.success(request, "Registration successful! You can now login.")
            return redirect('login')
    else:
        form = EmployeeRegistrationForm()
    return render(request, 'attendance/register.html', {'form': form})
