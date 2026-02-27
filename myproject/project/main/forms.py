# Импорт модулей Django для работы с формами
from django import forms
from django.contrib.auth.forms import UserCreationForm
# Импорт моделей приложения
from .models import CustomUser, Application, Review
# Импорт модуля для работы с регулярными выражениями
import re

# Форма регистрации пользователя
class CustomUserRegistrationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        # Вызов родительского конструктора
        super().__init__(*args, **kwargs)

        # Настройка подсказок для полей паролей
        self.fields['password1'].help_text = 'Минимум 8 символов'
        self.fields['password2'].help_text = 'Повторите пароль для подтверждения'
        self.fields['password1'].label = 'Пароль'
        self.fields['password2'].label = 'Подтверждение пароля'

        # Настройка подсказок для остальных полей
        self.fields['username'].help_text = 'Только латинские буквы и цифры, не менее 6 символов'
        self.fields['fio'].help_text = 'Только кириллические символы и пробелы'
        self.fields['phone'].help_text = 'Формат: 8(XXX)XXX-XX-XX'
        self.fields['email'].help_text = 'Введите действующий email адрес'

        # Настройка сообщений об ошибках для полей паролей
        self.fields['password1'].error_messages = {
            'required': 'Обязательное поле',
        }
        self.fields['password2'].error_messages = {
            'required': 'Обязательное поле',
        }

    # Валидация поля username
    def clean_username(self):
        username = self.cleaned_data['username']
        # Проверка формата логина (только латиница и цифры, минимум 6 символов)
        if not re.match(r'^[a-zA-Z0-9]{6,}$', username):
            raise forms.ValidationError('Логин должен содержать только латинские буквы и цифры, минимум 6 символов')

        # Проверка уникальности логина
        if CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError('Пользователь с таким логином уже существует')

        return username

    # Валидация поля fio
    def clean_fio(self):
        fio = self.cleaned_data['fio']
        # Проверка что ФИО содержит только кириллицу и пробелы
        if not re.match(r'^[а-яА-ЯёЁ\s]+$', fio):
            raise forms.ValidationError('ФИО должно содержать только кириллические символы и пробелы')
        return fio

    # Валидация поля phone
    def clean_phone(self):
        phone = self.cleaned_data['phone']
        # Проверка формата телефона
        if not re.match(r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$', phone):
            raise forms.ValidationError('Телефон должен быть в формате: 8(XXX)XXX-XX-XX')

        # Проверка уникальности телефона
        if CustomUser.objects.filter(phone=phone).exists():
            raise forms.ValidationError('Пользователь с таким телефоном уже существует')

        return phone

    # Валидация поля email
    def clean_email(self):
        email = self.cleaned_data['email']

        # Проверка уникальности email
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('Пользователь с таким email уже существует')

        return email

    # Общая валидация формы
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        # Проверка совпадения паролей
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError({
                'password2': 'Пароли не совпадают'
            })

    class Meta:
        model = CustomUser
        fields = ['username', 'fio', 'phone', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите логин'
            }),
            'fio': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите ФИО'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '8(XXX)XXX-XX-XX',
                'id': 'phone-input'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите email'
            }),
            'password1': forms.PasswordInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите пароль'
            }),
            'password2': forms.PasswordInput(attrs={
                'class': 'form-control',
                'placeholder': 'Повторите пароль'
            }),
        }
        labels = {
            'username': 'Логин',
            'fio': 'ФИО',
            'phone': 'Телефон',
            'email': 'Email',
            'password1': 'Пароль',
            'password2': 'Подтверждение пароля',
        }
        error_messages = {
            'username': {
                'required': 'Обязательное поле',
            },
            'fio': {
                'required': 'Обязательное поле',
            },
            'phone': {
                'required': 'Обязательное поле',
            },
            'email': {
                'required': 'Обязательное поле',
                'invalid': 'Введите корректный email адрес',
            },
        }

# Форма создания заявки на курс
class ApplicationForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Добавление подсказки для поля даты
        self.fields['desired_start_date'].help_text = 'Формат: ДД.ММ.ГГГГ'
        # Добавляем подсказку для поля курса
        self.fields['course'].help_text = 'Введите название курса'

    class Meta:
        model = Application
        fields = ['course', 'desired_start_date', 'payment_method']
        widgets = {
            'course': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите название курса'
            }),
            'desired_start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'payment_method': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'course': 'Наименование курса',
            'desired_start_date': 'Желаемая дата начала обучения',
            'payment_method': 'Способ оплаты',
        }
        error_messages = {
            'course': {
                'required': 'Обязательное поле',
            },
            'desired_start_date': {
                'required': 'Обязательное поле',
            },
            'payment_method': {
                'required': 'Обязательное поле',
            },
        }

# Форма добавления отзыва
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
        labels = {
            'rating': 'Оценка',
            'text': 'Текст отзыва',
        }
        error_messages = {
            'rating': {
                'required': 'Обязательное поле',
            },
            'text': {
                'required': 'Обязательное поле',
            },
        }