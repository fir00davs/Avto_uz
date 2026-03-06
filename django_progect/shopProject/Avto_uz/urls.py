# Здесь будут пути на странице сайта
from django.urls import path
from .views import *

urlpatterns = [
    # path('', main_page, name='main'),
    path('', MainPageView.as_view(), name='main'),  # Главная страница
    path('category/<int:pk>/', car_by_category, name='category'),  # Категории
    # path('car/<int:pk>', car_detail, name='car'),
    path('car/<int:pk>', CarDetail.as_view(), name='car'),  # Страница с деталими машин
    path('login/', login_user_view, name='login'),  # Форма входа
    path('logout/', logout_user_view, name='logout'),  # Форма выхода
    path('register/', register_user_view, name='register'),  # Форма регистрации
    path('search/', SearchCar.as_view(), name='search'),  # Поиск машин
    path('about/', about_page, name='about'),  # О сайте
    path('save_comment/<int:pk>/', save_comment, name='save_comment'),  # Форма сохранение комментария
    path('change_comment/<int:pk>/', CommentUpdate.as_view(), name='change_comment'),  # Форма изменение комментария
    path('delete_comment/<int:pk>/', comment_delete, name='delete_comment'),  # Форма удоление комментария
    path('profile/<int:pk>/', profile_user, name='profile'),  # Профиль пользователя
    path('edit_account_profile/', edit_account_profile, name='edit'),  # Редактирование аккаунта
    path('favorites/', favorites_list, name='favorites'),  # Лист любимых машин
    path('add_to_favorites/<int:pk>/', add_to_favorites, name='add_to_favorites'),  # Добавление листа любимых машин
    path('remove_from_favorites/<int:pk>/', remove_from_favorites, name='remove_from_favorites'),
    # Удаление листа любимых машин
    path('is_favorite/<int:pk>/', is_car_favorite, name='is_favorite'),  # Любимая мошина

]
