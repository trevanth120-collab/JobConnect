
from django import forms
from .models import Application, CandidateProfile, Job


# Application Form
class ApplicationForm(forms.ModelForm):

    class Meta:
        model = Application
        fields = ['candidate_name', 'candidate_email']

        widgets = {
            'candidate_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),
            'candidate_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email'
            }),
        }

    def clean_candidate_name(self):
        name = self.cleaned_data['candidate_name'].strip()

        if len(name) < 3:
            raise forms.ValidationError(
                "Name must contain at least 3 characters."
            )

        return name


# Candidate Profile Form
class CandidateProfileForm(forms.ModelForm):

    class Meta:
        model = CandidateProfile
        fields = ['full_name', 'phone', 'skills', 'resume']

        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your phone number'
            }),
            'skills': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your skills',
                'rows': 4
            }),
        }

    def clean_full_name(self):
        name = self.cleaned_data['full_name'].strip()

        if len(name) < 3:
            raise forms.ValidationError(
                "Full name must contain at least 3 characters."
            )

        return name

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()

        if not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError(
                "Enter a valid 10-digit phone number."
            )

        return phone


    def clean_resume(self):
        resume = self.cleaned_data.get('resume')

        if resume:
            allowed_extensions = ['.pdf', '.doc', '.docx']
            extension = resume.name.lower().rsplit('.', 1)[-1]

            if f'.{extension}' not in allowed_extensions:
                raise forms.ValidationError(
                    "Only PDF, DOC and DOCX files are allowed."
                )

            if resume.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Resume file size must not exceed 5 MB."
                )

        return resume

# Job Form
class JobForm(forms.ModelForm):

    class Meta:
        model = Job
        fields = ['title', 'company', 'salary', 'location']

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter job title'
            }),
            'company': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter company name'
            }),
            'salary': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter salary'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter job location'
            }),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()

        if len(title) < 3:
            raise forms.ValidationError(
                "Job title must contain at least 3 characters."
            )

        return title

    def clean_company(self):
        company = self.cleaned_data['company'].strip()

        if len(company) < 2:
            raise forms.ValidationError(
                "Company name must contain at least 2 characters."
            )

        return company
