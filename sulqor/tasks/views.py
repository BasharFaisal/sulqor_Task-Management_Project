from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Task, Category
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.db.models import Q

# تسجيل الدخول
def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'اسم المستخدم أو كلمة المرور غير صحيحة')
    return render(request, 'tasks/login.html')

# تسجيل حساب جديد
def register_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, 'كلمتا المرور غير متطابقتين')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'اسم المستخدم موجود مسبقًا')
        else:
            user = User.objects.create_user(username=username, email=email, password=password1)
            login(request, user)
            return redirect('dashboard')

    return render(request, 'tasks/register.html')

# تسجيل الخروج
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def delete_account_view(request):
    if request.method == "POST":
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, "تم حذف حسابك بنجاح")
        return redirect('login')  # أو صفحة تسجيل الدخول
    return render(request, 'tasks/delete_account.html')

# لوحة المهام
@login_required
def dashboard_view(request):
    category_filter = request.GET.get('category')
    status_filter = request.GET.get('status')

    tasks = Task.objects.filter(user=request.user)

    if category_filter:
        try:
            category_filter = int(category_filter)
            tasks = tasks.filter(category_id=category_filter)
        except ValueError:
            pass

    if status_filter in ['pending', 'completed']:
        tasks = tasks.filter(status=status_filter)

    categories = Category.objects.all()
    return render(request, 'tasks/dashboard.html', {
        'tasks': tasks,
        'categories': categories
    })

# إضافة مهمة جديدة
@login_required
def task_create(request):
    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        status = request.POST.get('status')
        category_id = request.POST.get('category')
        category = Category.objects.get(id=category_id) if category_id else None
        
        Task.objects.create(
            title=title,
            description=description,
            status=status,
            category=category,
            user=request.user
        )
        messages.success(request, "تم إضافة المهمة بنجاح!")
        return redirect('dashboard')
    
    categories = Category.objects.all()
    return render(request, 'tasks/task_form.html', {'categories': categories, 'action': 'إضافة'})

# تعديل مهمة
@login_required
def task_update(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    
    if request.method == "POST":
        task.title = request.POST.get('title')
        task.description = request.POST.get('description')
        task.status = request.POST.get('status')
        category_id = request.POST.get('category')
        task.category = Category.objects.get(id=category_id) if category_id else None
        task.save()
        messages.success(request, "تم تعديل المهمة بنجاح!")
        return redirect('dashboard')
    
    categories = Category.objects.all()
    return render(request, 'tasks/task_form.html', {'task': task, 'categories': categories, 'action': 'تعديل'})

# حذف مهمة
@login_required
def task_delete(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    messages.success(request, "تم حذف المهمة بنجاح!")
    return redirect('dashboard')

@login_required
def profile(request):
    user = request.user

    if request.method == "POST":
        name = request.POST.get("username")
        email = request.POST.get("email")

        if name and email:
            user.username = name
            user.email = email
            user.save()
            messages.success(request, "تم تحديث بياناتك بنجاح ✅")
            return redirect("profile")

    return render(request, "tasks/profile.html", {"user": user})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # يبقي المستخدم مسجّل الدخول
            messages.success(request, "تم تغيير كلمة المرور بنجاح!")
            return redirect('profile')
        else:
            messages.error(request, "حدث خطأ، تحقق من البيانات!")
    else:
        form = PasswordChangeForm(user=request.user)

    return render(request, 'tasks/change_password.html', {'form': form})

@login_required
def dashboard_view(request):
    category_filter = request.GET.get('category')
    status_filter = request.GET.get('status')
    search_query = request.GET.get('q', '').strip()

    tasks = Task.objects.filter(user=request.user)

    if category_filter:
        try:
            category_filter = int(category_filter)
            tasks = tasks.filter(category_id=category_filter)
        except ValueError:
            pass

    if status_filter in ['pending', 'completed']:
        tasks = tasks.filter(status=status_filter)

    if search_query:
        tasks = tasks.filter(
            Q(title__icontains=search_query) | Q(description__icontains=search_query)
        )

    categories = Category.objects.all()

    # إذا كان طلب AJAX فقط أرسل الجزئية
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'tasks/dashboard_partial.html', {'tasks': tasks})

    return render(request, 'tasks/dashboard.html', {
        'tasks': tasks,
        'categories': categories,
        'search_query': search_query
    })