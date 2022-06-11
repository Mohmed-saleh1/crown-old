from django import forms


class ReservationForm(forms.ModelForm):
    class Meta:
        widgets = {
            'first_name': forms.TextInput(attrs={'size': 10}),
            'middle_name': forms.TextInput(attrs={'size': 10}),
            'last_name': forms.TextInput(attrs={'size': 10}),
            'inv_num': forms.TextInput(attrs={'size': 10}),
            'passport_num': forms.TextInput(attrs={'size': 10}),
            'phone': forms.TextInput(attrs={'size': 13})
        }
