from django import forms


class GithubUrlValidationMixin:
    def clean_github_url(self):
        github_url = self.cleaned_data.get('github_url')
        if github_url and 'github.com' not in github_url:
            raise forms.ValidationError('Ссылка должна вести на GitHub (github.com).')
        return github_url
    