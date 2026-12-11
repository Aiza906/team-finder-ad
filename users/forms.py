from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

User = get_user_model()


class UserRegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['name', 'surname', 'email', 'password1', 'password2']
        labels = {
            'name': 'Имя',
            'surname': 'Фамилия',
            'email': 'Email',
        }


class UserLoginForm(AuthenticationForm):
    username = forms.EmailField(label='Email')


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name', 'surname', 'avatar', 'about', 'phone', 'github_url']
        labels = {
            'name': 'Имя',
            'surname': 'Фамилия',
            'avatar': 'Аватар',
            'about': 'О себе',
            'phone': 'Телефон',
            'github_url': 'Ссылка на GitHub',
        }

    def clean_github_url(self):
        github_url = self.cleaned_data.get('github_url')
        if github_url and 'github.com' not in github_url:
            raise forms.ValidationError('Ссылка должна вести на GitHub (github.com).')
        return github_url
    