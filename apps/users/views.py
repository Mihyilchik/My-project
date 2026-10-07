from django.contrib.auth import login,  logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.conf import settings
from django.contrib.auth.decorators import login_required 



def register_view(request):
    form = UserCreationForm(request.POST or None)
    
    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect('users:login')
            
    return render(request, 'users/pages/register.html', {'form': form})


def login_view(request):
    form = AuthenticationForm(data=request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            login(request, form.get_user())
            next_url = request.GET.get('next', settings.DEFAULT_LOGIN_REDIRECT_URL) # В next будет '/posts/add/', например.
            return redirect(next_url)

    return render(request, 'users/pages/login.html', {'form': form})


@login_required
def profile_view(request):
    user_products = request.user.products.all() 
    context = {
        'products': user_products
    }
    return render(request, 'users/pages/profile.html', context)


@require_POST
def logout_view(request):
    logout(request)
    return redirect("blog:home_page")

