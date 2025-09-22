from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Submit, Field
from django import forms
from django.utils import timezone
from django.forms import ModelForm, Textarea, DateField, ChoiceField, CharField, DateInput, TextInput
from .models import Usuarios
from .models import PuntoTuristico
from .models import Evento
from .models import CategoriaTurismo
from .models import CategoriaEvento
from .models import TipoUsuario
from .models import Ubicaciones
from .models import Dia
from .models import Multimedio, MultimedioPuntoTuristico
from .models import Seguidores
from .models import Calendario
from .models import ProcesoPermisos
from .models import Permisos
from .models import Lugar
from .models import PuntoFavorito
from .models import MultimedioEvento
from .choices import sexos


class usuarioForm(forms.ModelForm):
    class Meta:
        model = Usuarios
        fields = ['first_name','last_name','username','password','email','imagen','telefono']
    def save(self, commit=True):
        user=super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user = super().save(commit=True)


class puntoTuristicoForm(forms.ModelForm):
    class Meta:
        model = PuntoTuristico
        exclude = ('puntoNumVisitas',)

class categoriaTurismoForm(forms.ModelForm):
    class Meta:
        model = CategoriaTurismo
        fields = '__all__'

class eventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = '__all__'

class categoriaEventoForm(forms.ModelForm):
    class Meta:
        model = CategoriaEvento
        fields = '__all__'
        widgets = {
            'cateventodescrip': TextInput(attrs={'autofocus': True, 'size': 80, 'placeholder':'Tipo de evento', 'class':'w3-input w3-border'}),
        }

class ubicacionesForm(forms.ModelForm):
    class Meta:
        model = Ubicaciones
        fields = '__all__'
        widgets = {
            'ubicNombre': TextInput(attrs={'autofocus': True, 'size': 80, 'placeholder':'Tipo de evento',  'class':'w3-input w3-border'}),
        }

class diaForm(forms.ModelForm):
    class Meta:
        model = Dia
        fields = '__all__'
        widgets = {
            'diaFecha': forms.DateInput(format='%d-%m-%Y', attrs={'type': 'date'}),
        }

    def clean_diaFecha(self):
        dia_fecha = self.cleaned_data['diaFecha']
        if dia_fecha < timezone.now().date():
            raise forms.ValidationError("La fecha debe ser posterior o igual a la fecha actual.")
        return dia_fecha

class multimedioForm(forms.ModelForm):
    class Meta:
        model = Multimedio
        exclude = ('esImagen',)

class multimedioForm2(forms.ModelForm):
    class Meta:
        model = Multimedio
        exclude = ('esImagen','ubicacionesID',)

class multimedioEventoForm(forms.ModelForm):
    class Meta:
        model = MultimedioEvento
        fields = '__all__'

class seguidoresForm(forms.ModelForm):
    class Meta:
        model = Seguidores
        fields = '__all__'

class calendarioForm(forms.ModelForm):
    class Meta:
        model = Calendario
        fields = '__all__'
        widgets = {
            'horarioInicio': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
            'horarioFin': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
        }

class procesoPermisosForm(forms.ModelForm):
    class Meta:
        model = ProcesoPermisos
        fields = '__all__'

class permisosForm(forms.ModelForm):
    class Meta:
        model = Permisos
        fields = '__all__'

class lugarForm(forms.ModelForm):
    class Meta:
        model = Lugar
        fields = '__all__'

class puntoFavoritoForm(forms.ModelForm):
    class Meta:
        model = PuntoFavorito
        fields = '__all__'

class multimedioPuntoForm(forms.ModelForm):
    class Meta:
        model = MultimedioPuntoTuristico
        exclude = ('esImagen',)


class CrearMultimedioYEventoForm(forms.ModelForm):
    class Meta:
        model = Multimedio
        exclude = ('esImagen','ubicacionesID',)

    eventoID = forms.ModelChoiceField(queryset=Evento.objects.all())

    def save(self, commit=True):
        evento_id = self.cleaned_data['eventoID']
        mmPath = self.cleaned_data['mmPath']
        mmStatus = self.cleaned_data['mmStatus']
        esImagen = 1 if mmPath.name.endswith(('.jpg', '.jpeg', '.png', '.gif')) else 2

        multimedio = Multimedio.objects.create(mmPath=mmPath, esImagen=esImagen,mmStatus=mmStatus)
        multimedio_evento = MultimedioEvento.objects.create(eventoID=evento_id, mmID=multimedio, estatus=mmStatus)

        return multimedio_evento

