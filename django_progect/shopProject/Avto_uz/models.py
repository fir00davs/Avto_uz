from django.contrib.auth.models import User
from django.db import models

# Create your models here.
from django.urls import reverse


# Категории автомобилей с баннерами
class Category(models.Model):
    title = models.CharField(max_length=60, verbose_name='Название категории')  # Имя категории
    banner = models.ImageField(upload_to='banner/', null=True, blank=True,
                               verbose_name='Банер или акции')  # Банер или акции

    def __str__(self):
        return self.title

    def get_absolute_url(self):  # Создаётся умная сылка
        return reverse('category', kwargs={'pk': self.pk})

    class Meta:
        verbose_name = 'Категорию'
        verbose_name_plural = 'Категории'


# Салоны/продавцы с контактами
class Seller(models.Model):
    name = models.CharField(max_length=150, verbose_name='Имя компании или продовца')
    phone = models.CharField(max_length=20, verbose_name='Номер телефона салона')
    email = models.EmailField(verbose_name='Email салона')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')  # Дата создание
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')  # Дата обновления

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Продавца'
        verbose_name_plural = 'Продавцы'


# Основная модель автомобилей
class Car(models.Model):
    title = models.CharField(max_length=150, verbose_name='Название машин')  # Название
    price = models.CharField(max_length=150, verbose_name='Цена давать в долорах')  # Цена
    description = models.TextField(verbose_name='Характеристика или коментарии от продовца')  # Характеристика
    released = models.CharField(max_length=30, verbose_name='Дата выхода')  # Дата выхода
    category = models.ManyToManyField(Category, verbose_name='Категории')  # Категории
    photo = models.ImageField(upload_to='images/', verbose_name='Фото машины')  # Фото
    video = models.FileField(upload_to='video/', null=True, blank=True, verbose_name='Видео')  # Видео
    trailer = models.TextField(verbose_name='Трайлер', null=True, blank=True)  # Трайлер
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')  # Дата создание
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')  # Дата обновления
    views = models.ManyToManyField('Ip', verbose_name='Просмотры', null=True, blank=True)  # Просмотры
    seller = models.ForeignKey(Seller, on_delete=models.SET_NULL, verbose_name='Продавец', null=True, blank=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):  # Создаётся умная сылка
        return reverse('car', kwargs={'pk': self.pk})

    def count_comment(self):
        if self.comment_set.all():
            return self.comment_set.all().count()
        else:
            return 0

    def count_views(self):
        if self.views:
            return self.views.count()
        else:
            return 0

    count_comment.short_description = 'Кол-во комментариев'
    count_views.short_description = 'Просмотры'

    class Meta:
        verbose_name = 'Машину'
        verbose_name_plural = 'Машины'


# Характеристики
class SystemCharacteristics(models.Model):
    tax = models.CharField(max_length=20, null=True, blank=True, verbose_name='Налог на машину')  # Налог
    equipment = models.CharField(max_length=100, null=True, blank=True,
                                 verbose_name='Комплектация машины')  # Комплектация
    engine = models.CharField(max_length=100, null=True, blank=True, verbose_name='Двигатель машины')  # Двигатель
    box = models.CharField(max_length=100, null=True, blank=True, verbose_name='Коробка машины')  # Коробка
    drive = models.CharField(max_length=70, null=True, blank=True, verbose_name='Привод в машине')  # Привод
    steering = models.CharField(max_length=100, null=True, blank=True, verbose_name='Руль на какой стороне')  # Руль
    body = models.CharField(max_length=70, null=True, blank=True, verbose_name='Кузов машины')  # Кузов
    color = models.CharField(max_length=100, null=True, blank=True, verbose_name='Цвет машины')  # Цвет
    car = models.OneToOneField(Car, on_delete=models.CASCADE, verbose_name='Машина')

    def __str__(self):
        return f'Характеристики машины {self.car.title}'

    class Meta:
        verbose_name = 'Характеристики машины'
        verbose_name_plural = 'Характеристики машины'


# Комментарии пользователей
class Comment(models.Model):
    text = models.CharField(max_length=300, verbose_name='Текст комментария')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name='Машина')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')  # Дата создание
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')  # Дата обновления

    def __str__(self):
        return f'Комментарий от {self.author.username} для машины {self.car.title}'

    def get_absolute_url(self):  # Создаётся умная сылка
        return reverse('car', kwargs={'pk': self.pk})

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'


# Профиль пользователя
class ProfileUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    photo = models.ImageField(upload_to='profile/', verbose_name='Фото профеля', null=True, blank=True)
    is_online = models.BooleanField(default=False, verbose_name='Статус профиля')
    about = models.CharField(max_length=250, verbose_name='О себе', null=True, blank=True)
    location = models.CharField(max_length=50, verbose_name='Место нахождение', null=True, blank=True)

    def __str__(self):
        return f'Профиль пользователя {self.user.username}'

    def get_photo(self):
        if self.photo:
            return self.photo.url
        else:
            return 'https://avatars.mds.yandex.net/i?id=a6b003516cdff15059c1b8dcbf178307636e6c61-5537386-images-thumbs&n=13'

    def count_comment(self):
        if self.user.comment_set.all():
            return self.user.comment_set.all().count()
        else:
            return 0

    class Meta:
        verbose_name = 'Профель'
        verbose_name_plural = 'Профели'


# Отслеживание просмотров
class Ip(models.Model):
    ip = models.CharField(max_length=100, verbose_name='API посетителей')

    def __str__(self):
        return self.ip

    class Meta:
        verbose_name = 'API посетителя'
        verbose_name_plural = 'API посетителей'


# Избраное
class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь', related_name='favorites')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name='Машина', related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    def __str__(self):
        return f'{self.user.username} - {self.car.title}'

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранные'
        unique_together = ('user', 'car')
