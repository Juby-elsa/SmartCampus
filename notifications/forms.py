from django import forms

class ManualNotificationForm(forms.Form):
    recipient_email = forms.EmailField(label="Recipient Email", help_text="Enter student's email")
    subject = forms.CharField(max_length=200)
    message = forms.CharField(widget=forms.Textarea)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-[#F36F21]'
            })
