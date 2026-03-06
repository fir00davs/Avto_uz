from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse

from .models import Category, Car, SystemCharacteristics, Comment, ProfileUser, Ip, Favorite
from .forms import LoginForm, RegisterForm, CommentForm, EditAccountForm, EditProfileUserForm
from django.views.generic import ListView, UpdateView, DetailView
from .tests import get_client_ip


# def main_page(request):
#     cars = Car.objects.all().order_by('-created_at')
#     categories = Category.objects.all()
#
#     context = {
#         'title': 'Avto_uz купи качественую машину',
#         'cars': cars,
#         'categories': categories
#     }
#
#     return render(request, 'Avto_uz/index.html', context)

# Главная страница
class MainPageView(ListView):
    model = Car
    context_object_name = 'cars'
    template_name = 'Avto_uz/index.html'
    ordering = '-created_at'
    paginate_by = 20

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Avto_uz купи качественую машину'
        context['categories'] = Category.objects.all()
        return context


# Фильтрация машин по категориям
def car_by_category(request, pk):
    cars = Car.objects.filter(category=pk).order_by('-created_at')
    category = Category.objects.get(pk=pk)
    categories = Category.objects.all()  # Вытаскивает все категории для баннера

    context = {
        'title': f'Avto_uz {category.title}',
        'cars': cars,
        'category': category,
        'categories': categories  # Вытаскивает все баннеры
    }
    return render(request, 'Avto_uz/index.html', context)


# def car_detail(request, pk):
#     car = Car.objects.get(pk=pk)
#     system = SystemCharacteristics.objects.get(car=car)
#     same_cars = Car.objects.filter(category__in=car.category.all())
#
#     context = {
#         'car': car,
#         'title': f'Avto_uz {car.title}',
#         'system': system,
#         'same_cars': same_cars.exclude(pk=car.pk).distinct().order_by('-created_at')[:8],
#         'form': CommentForm(),
#         'comments': Comment.objects.filter(car=car)
#     }
#
#     return render(request, 'Avto_uz/car_detail.html', context)

# Детальная страница
class CarDetail(DetailView):
    model = Car
    context_object_name = 'car'

    def get_context_data(self, **kwargs):
        context = super(CarDetail, self).get_context_data()
        car = context['car']
        system = SystemCharacteristics.objects.get(car=car)
        same_cars = Car.objects.filter(category__in=car.category.all())
        context['system'] = system
        context['same_cars'] = same_cars.exclude(pk=car.pk).distinct().order_by('-created_at')[:8]
        context['form'] = CommentForm()
        context['comments'] = Comment.objects.filter(car=car)

        ip = get_client_ip(self.request)
        if Ip.objects.filter(ip=ip).exists():
            car.views.add(Ip.objects.get(ip=ip))
        else:
            Ip.objects.create(ip=ip)
            car.views.add(Ip.objects.get(ip=ip))

        return context


# Авторизация
def login_user_view(request):
    if request.user.is_authenticated:
        return redirect('main')
    else:
        if request.method == 'POST':
            form = LoginForm(data=request.POST)
            if form.is_valid():
                user = form.get_user()
                if user:
                    login(request, user)
                    return redirect('main')

        else:
            form = LoginForm()

        context = {
            'title': 'Авторизация',
            'form': form
        }

        return render(request, 'Avto_uz/login.html', context)


# Выход из профиля
def logout_user_view(request):
    logout(request)
    return redirect('main')


# Регистрация
def register_user_view(request):
    if request.user.is_authenticated:
        return redirect('main')
    else:
        if request.method == 'POST':
            # Логика регистрации
            form = RegisterForm(data=request.POST)
            if form.is_valid():
                user = form.save()
                profile = ProfileUser.objects.create(user=user)
                profile.save()
                return redirect('login')
        else:
            form = RegisterForm()
        context = {
            'title': 'Регистрация',
            'form': form
        }
        return render(request, 'Avto_uz/register.html', context)


# Поиск машин
class SearchCar(MainPageView):
    def get_queryset(self):
        word = self.request.GET.get('q', '')
        if word:
            cars = Car.objects.filter(title__icontains=word).order_by('-created_at')
        else:
            cars = Car.objects.all().order_by('-created_at')
        return cars

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        return context


# О сайте
def about_page(request):
    context = {
        'title': 'О сайте - Avto_uz',
    }
    return render(request, 'Avto_uz/about.html', context)


# Сохранение комментарий
def save_comment(request, pk):
    if request.user.is_authenticated and request.method == 'POST':
        try:
            car = Car.objects.get(pk=pk)
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.author = request.user
                comment.car = car
                comment.save()

            return redirect('car', car.pk)
        except:
            return redirect('main')
    else:
        return redirect('login')


# Редактирование комментарий
class CommentUpdate(UpdateView):
    form_class = CommentForm
    model = Comment

    def get_success_url(self):
        comment = Comment.objects.get(pk=self.kwargs['pk'])
        return reverse('car', kwargs={'pk': comment.car.pk})

    def form_valid(self, form):
        try:
            comment = Comment.objects.get(pk=self.kwargs['pk'])
            if self.request.user == comment.author and self.request.user.is_authenticated:
                return super(CommentUpdate, self).form_valid(form)
            else:
                return redirect('main')
        except:
            return redirect('main')


# Удаление комментарий
def comment_delete(request, pk):
    if request.user.is_authenticated:
        try:
            comment = Comment.objects.get(pk=pk, author=request.user)
            comment.delete()
            return redirect('car', comment.car.pk)
        except:
            return redirect('main')
    else:
        return redirect('main')


# Профиль пользователя
def profile_user(request, pk):
    if request.user.is_authenticated:
        try:
            profile = ProfileUser.objects.get(user=pk)
            context = {
                'title': f'Профиль {profile.user.username}',
                'profile': profile,
                'account_form': EditAccountForm(instance=request.user),
                'profile_form': EditProfileUserForm(instance=request.user.profileuser)
            }
            return render(request, 'Avto_uz/profile.html', context)
        except:
            return redirect('main')
    else:
        return redirect('login')


# Редактировать акаунт
def edit_account_profile(request):
    if request.user.is_authenticated and request.method == 'POST':
        account_form = EditAccountForm(request.POST, instance=request.user)
        profile_form = EditProfileUserForm(request.POST, request.FILES, instance=request.user.profileuser)
        if account_form.is_valid() and profile_form.is_valid():
            profile_form.save()
            account_form.save()

            data = account_form.cleaned_data
            user = User.objects.get(id=request.user.id)
            if user.check_password(data['old_password']):
                if data['old_password'] != data['new_password'] and data['new_password'] == data['new_password2']:
                    user.set_password(data['new_password'])
                    user.save()
                    update_session_auth_hash(request, user)

            return redirect('profile', user.pk)
        else:
            return redirect('login')


# Избранное
def favorites_list(request):
    if request.user.is_authenticated:
        favorites = Favorite.objects.filter(user=request.user).select_related('car')
        cars = [fav.car for fav in favorites]
        categories = Category.objects.all()

        context = {
            'title': 'Мои избранные машины',
            'cars': cars,
            'categories': categories,
            'is_favorites_page': True
        }
        return render(request, 'Avto_uz/index.html', context)
    else:
        return redirect('login')


# Добавление избранное
def add_to_favorites(request, pk):
    if request.user.is_authenticated and request.method == 'POST':
        try:
            car = Car.objects.get(pk=pk)
            favorite, created = Favorite.objects.get_or_create(user=request.user, car=car)

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'is_favorite': True,
                    'message': 'Добавлено в избранное'
                })
            return redirect('car', car.pk)
        except:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Ошибка'})
            return redirect('main')
    else:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Не авторизирован'})
        return redirect('login')


# Удаление избранное
def remove_from_favorites(request, pk):
    if request.user.is_authenticated and request.method == 'POST':
        try:
            car = Car.objects.get(pk=pk)
            Favorite.objects.filter(user=request.user, car=car).delete()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'is_favorite': False,
                    'message': 'Удалено из избранного'
                })
            return redirect('car', car.pk)
        except:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Ошибка'})
            return redirect('main')
    else:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Не авторизирован'})
        return redirect('login')


# Изброная машина
def is_car_favorite(request, pk):
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, car_id=pk).exists()
        return JsonResponse({'is_favorite': is_favorite})
    return JsonResponse({'is_favorite': False})
