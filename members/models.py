from django.contrib.auth.models import User
from django.db import models
#from members.choices import sexos
from members.choices import status
from members.choices import eventoStatus
from members.choices import eventoConfirmado,ubicacionConfirmado
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from datetime import datetime


class TipoUsuario(models.Model):
    tipousuarioid = models.AutoField(db_column='tipoUsuarioID', primary_key=True)
    tipousuariodescripcion = models.CharField(db_column='tipoUsuarioDescripcion', max_length=40, blank=True, null=True)
    tipousuariostatus = models.IntegerField(db_column='tipoUsuarioStatus',choices=status,default=1, blank=True, null=True)

    def __str__(self):
        fila = "" + self.tipousuariodescripcion
        return fila
    class Meta:
        ordering=['tipousuarioid']

class Usuarios(User):
    #nombre = models.CharField(max_length=100, verbose_name='nombre',blank=False,null=False)
    correo = models.CharField(max_length=100, verbose_name='Correo', blank=True, null=True)
    imagen = models.ImageField(upload_to='carpeta de imagenes', verbose_name='Imagen',  blank=True, null=True)
    telefono = models.CharField(max_length=100, verbose_name='telefono', blank=True, null=True)
    #genero = models.CharField(max_length=1,choices=sexos,default='F', blank=True, null=True)
    #fechaN = models.Charfield(max_lenght=100, verbose_name="Fecha de nacimiento",null=True)
    #fechaN = models.DateField(verbose_name='fecha de nacimiento', blank=True, null=True)
    tipoUsuarioID = models.ForeignKey(TipoUsuario, on_delete=models.PROTECT, db_column='tipoUsuarioID',verbose_name='Tipo de Usuario',default=1,blank=False,null=False)
    #login = models.CharField(max_length=100, verbose_name='login',blank=False,null=False)
    #password = models.CharField(max_length=100, verbose_name='password',blank=False,null=False)
    usuarioStatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')

    def __str__(self):
        fila = f"{self.first_name} {self.last_name}"
        return fila

    class Meta:
        ordering = ['id']
    def to_dict(self):
        return {
        'id': self.id,
        'nombre': f"{self.first_name} {self.last_name}",
        'correo': self.correo,
        'imagen': str(self.imagen),
        'telefono': self.telefono,
        'genero': self.genero,
        'tipoUsuarioID': self.tipoUsuarioID.to_dict(),
        'login': self.login,
        'password': self.password,
        'usuarioStatus': self.usuarioStatus,
    }


class CategoriaTurismo(models.Model):
    catturid = models.AutoField(db_column='catTurID', primary_key=True)  # Field name made lowercase.
    catturdescrip = models.CharField(db_column='catTurDescrip', max_length=40, blank=True,verbose_name='Categoría', null=True)  # Field name made lowercase.
    catturstatus = models.IntegerField(db_column='catTurStatus',choices=status,default=1, blank=True,verbose_name='Estatus', null=True)  # Field name made lowercase.
    def __str__(self):
        fila = "" + self.catturdescrip
        return fila
    class Meta:
        ordering = ['catturid']

class PuntoTuristico(models.Model):
    id = models.AutoField(primary_key=True)
    puntoNombre = models.CharField(max_length=100, verbose_name='nombre')
    puntoDir = models.CharField(max_length=100, verbose_name='Dirección')
    url = models.ImageField(upload_to='carpeta de imagenes', verbose_name='Imagen', null=True)
    puntoRef = models.CharField(max_length=100, verbose_name='Referencia de dirección')
    puntoCol = models.CharField(max_length=100, verbose_name='Colonia')
    puntoCP = models.CharField(max_length=100, verbose_name='Código postal')
    puntoLocalidad = models.CharField(max_length=100, verbose_name='Localidad')
    puntoInfromacion = models.TextField(max_length=500, verbose_name='Información')
    puntoHorario = models.CharField(max_length=100, verbose_name='Horario')
    puntoNumVisitas = models.IntegerField(verbose_name='Número de visitas')
    puntoCatID = models.ForeignKey(CategoriaTurismo, on_delete=models.PROTECT, db_column='puntoCatID', blank=True,verbose_name='Categoría', null=True)
    puntoObsverv = models.CharField(max_length=100, verbose_name='Observaciones')
    puntoStatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')
    latitude = models.CharField(max_length=100, null=True, verbose_name='Latitud', default="27.491704211877703")
    longitude = models.CharField(max_length=100, null=True, verbose_name='Longitud', default="-109.92804050445558")

    def __str__(self):
        fila = "" + self.puntoNombre
        return fila

    class Meta:
        ordering = ['id']



class CategoriaEvento(models.Model):
    cateventoid = models.AutoField(db_column='catEventoID', primary_key=True)  # Field name made lowercase.
    cateventodescrip = models.CharField(db_column='catEventoDescrip', max_length=40, blank=True,verbose_name='Categoría', null=True)  # Field name made lowercase.
    cateventostatus = models.IntegerField(db_column='catEventoStatus', blank=True,choices=status,default=1, verbose_name='Estatus', null=True)  # Field name made lowercase.
    def __str__(self):
        fila = "" + self.cateventodescrip
        return fila
    class Meta:
        ordering=['cateventoid']
    def delete(self, using=None, keep_parents=False):
        super().delete()
    def to_dict(self):
        return {
        'cateventoid': self.cateventoid,
        'cateventodescrip': self.cateventodescrip,
        'cateventostatus': self.cateventostatus,
    }



class Ubicaciones(models.Model):
    ubicID = models.AutoField(blank=False, verbose_name='Id del evento',null=False, primary_key=True)
    usuarioID = models.ForeignKey(Usuarios, on_delete=models.PROTECT,verbose_name='ID usuario',blank=False,null=False,default=2)
    ubicNombre = models.CharField(blank=False, verbose_name='Nombre de la ubicacion',null=False,max_length=50)
    ubicDescripExt = models.TextField(blank=True, verbose_name='Descripcion extendida',null=True,max_length=255)
    ubicDir = models.CharField(blank=True, verbose_name='Direccion',null=True,max_length=100)
    ubicRef = models.CharField(blank=True, verbose_name='Referencia',null=True,max_length=100)
    ubicCol = models.CharField(blank=True, verbose_name='Colonia',null=True,max_length=100)
    ubicCd = models.CharField(blank=True, verbose_name='Ciudad',null=True,max_length=100)
    ubicEstado = models.CharField(blank=True, verbose_name='Estado',null=True,max_length=100)
    ubicContacto =models.CharField(blank=True, verbose_name='Contacto',null=True,max_length=100)
    ubicTel = models.CharField(blank=True, verbose_name='Tel',null=True,max_length=100)
    ubicCorreo = models.CharField(blank=True, verbose_name='Correo',null=True,max_length=100)
    ubicURL = models.CharField(blank=True, verbose_name='URL',null=True,max_length=100)
    mmLimite = models.IntegerField(verbose_name='Limite de multimedios', blank=False, null=False,default=10)
    mmResta = models.IntegerField(verbose_name='Multimedios restantes', blank=False, null=False,default=0)
    horario = models.CharField(blank=True, verbose_name='Horario de atención en oficinas',null=True,max_length=100)
    ubicLatitud = models.CharField(blank=True, verbose_name='Latitud',null=True,max_length=100, default="27.491704211877703")
    ubicLongitud = models.CharField(blank=True, verbose_name='Longitud',null=True,max_length=100,default="-109.92804050445558")
    ubicStatus = models.IntegerField(verbose_name='Estado de la ubicacion',choices=status, default=2, blank=False, null=False)
    ubicConfirmacion = models.IntegerField(verbose_name='Confirmacion',choices=ubicacionConfirmado,default=2,blank=False, null=False )



    def clean(self):
        super(Ubicaciones, self).clean()
        try:
            float(self.ubicLatitud)
        except ValueError:
            raise ValidationError('El campo latitud solo permite numeros enteros/decimales')
        try:
            float(self.ubicLongitud)
        except ValueError:
            raise ValidationError('El campo longitud solo permite numeros enteros/decimales')
    def __str__(self):
        fila = "" + self.ubicNombre
        return fila
    def delete(self, using=None, keep_parents=False):
        super().delete()
    def to_dict(self):
        return {
            'ubicID': self.ubicID,
            'ubicNombre': self.ubicNombre,
            'ubicDescripExt': self.ubicDescripExt,
            'ubicDir': self.ubicDir,
            'ubicRef': self.ubicRef,
            'ubicCol': self.ubicCol,
            'ubicCd': self.ubicCd,
            'ubicEstado': self.ubicEstado,
            'ubicContacto': self.ubicContacto,
            'ubicTel': self.ubicTel,
            'ubicCorreo': self.ubicCorreo,
            'ubicURL': self.ubicURL,
            'ubicLatitud': self.ubicLatitud,
            'ubicLongitud': self.ubicLongitud,
            'ubicStatus': self.ubicStatus,
        }
    def to_dict2(self):
        return {
            'nombre': self.ubicNombre,
            'latitude': self.ubicLatitud,
            'longitude': self.ubicLongitud,
            'direccion': self.ubicDir,
        }

class Evento(models.Model):
    eventoID = models.AutoField(primary_key=True,default=None)  # Field name made lowercase.
    eventoNombre = models.CharField(verbose_name='Nombre del evento', max_length=40, blank=False, null=False,default=None)  # Field name made lowercase.
    eventoDescripExt = models.TextField(verbose_name='Observaciones', max_length=255, blank=True, null=True)  # Field name made lowercase
    eventoURLVentas = models.CharField(verbose_name='URL venta de boletos', max_length=200, blank=True, null=True)  # Field name made lowercase.
    catID = models.ForeignKey(CategoriaEvento, on_delete=models.PROTECT,blank=False,verbose_name='Categoría evento', null=False,default=None)
    usuarioID = models.ForeignKey(Usuarios, on_delete=models.PROTECT,verbose_name='ID usuario',blank=False,null=False,default=2)

    ubicID = models.ForeignKey(Ubicaciones, on_delete=models.PROTECT, blank=False,verbose_name='Ubicacion del evento', null=False,default=None)
    EventoConfirmado = models.IntegerField(verbose_name='Estatus de confirmacion',choices=eventoConfirmado,default=2, blank=False, null=False)  # Field name made lowercase.
    EventoStatus = models.IntegerField(verbose_name='Estatus del evento',choices=eventoStatus,default=4, blank=False, null=False)  # Field name made lowercase.
    def __str__(self):
        fila = "" + self.eventoNombre
        return fila
    class Meta:
        ordering = ['eventoID']
    def to_dict(self):
        return {
            'eventoID': self.eventoID,
            'eventoNombre': self.eventoNombre,
            'eventoDescripExt': self.eventoDescripExt,
            'eventoURLVentas': self.eventoURLVentas,
            'catID': self.catID.to_dict(),
            'usuarioID': self.usuarioID.to_dict(),
            'ubicID': self.ubicID.to_dict(),
            'EventoConfirmado': self.EventoConfirmado,
            'EventoStatus': self.EventoStatus,
        }
    def to_dict2(self):
        multimedia = []
        for mm in self.ubicID.multimedio_set.filter(mmStatus=1):
            multimedia.append("https://alexramval.pythonanywhere.com/api/carpeta%20de%20imagenes/carpeta%20de%20imagenes/" + mm.mmPath.url[45:])
        calendarios = []
        for calendario in Calendario.objects.filter(eventoID=self.eventoID):
            calendarios.append(calendario.to_dict2())
        return {
            'id': self.eventoID,
            'nombre': self.eventoNombre,
            'catID': self.catID.cateventodescrip,
            'informacion': self.eventoDescripExt,
            'ubicacion': self.ubicID.to_dict2(),
            'multimedio': multimedia,
            'calendarios': calendarios
        }

class Lugar(models.Model):
    lugarID = models.AutoField(primary_key=True,default=None)  # Field name made lowercase.
    ubicID = models.ForeignKey(Ubicaciones, on_delete=models.PROTECT, blank=False,verbose_name='Lugar del evento', null=False,default=None)
    def __str__(self):
        fila = "" + self.ubicID
        return fila
    def delete(self, using=None, keep_parents=False):
        super().delete()
    def to_dict(self):
        return {
            'lugarID': self.lugarID,
            'ubicID': self.ubicID,
        }

class Dia(models.Model):
    diaId = models.AutoField(blank=False, verbose_name='Id del evento',null=False, primary_key=True)
    diaFecha = models.DateField(verbose_name='fecha', blank=False, null=False)
    diaStatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')
    

    def __str__(self):
        return self.formatted_diaFecha()

    def formatted_diaFecha(self):
        return self.diaFecha.strftime("%d-%m-%Y")
    def delete(self, using=None, keep_parents=False):
        super().delete()
    def to_dict(self):
        return {
        'diaId': self.diaId,
        'diaFecha': self.formatted_diaFecha(),
        'diaStatus': self.diaStatus,
    }
    def to_dict2(self):
        return {
        'fecha': self.formatted_diaFecha(),
    }

class Multimedio(models.Model):
    mmID = models.AutoField(blank=False, verbose_name='Id',null=False, primary_key=True)
    #mmDescrip = models.TextField(blank=False, verbose_name='Descripcion',null=False,max_length=255)
    esImagen = models.IntegerField(null=False,blank=False,verbose_name='Estatus')
    mmPath = models.FileField(
        upload_to='carpeta de imagenes',
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'gif', 'mp4', 'webm'])]
    )
    ubicacionesID = models.ForeignKey(Ubicaciones, on_delete=models.PROTECT, blank=True,verbose_name='Ubicacion', null=True)
    mmStatus = models.IntegerField(null=False,blank=False,choices=status,default=2,verbose_name='Estatus')
    def __str__(self):
        fila = "" + self.ubicacionesID.ubicNombre
        return fila


    def __str__(self):
        fila = "Multimedio " 
        return fila
    def delete(self, using=None, keep_parents=False):
        self.mmPath.storage.delete(self.mmPath.name)
        super().delete()
    def to_dict(self):
        return {
            'mmID': self.mmID,
            'mmDescrip': self.mmDescrip,
            'esImagen': self.esImagen,
            'mmPath': "https://alexramval.pythonanywhere.com/api/carpeta%20de%20imagenes/carpeta%20de%20imagenes/" + self.mmPath.url[45:] if self.mmPath else None,
            'ubicacionesID': self.ubicacionesID_id,
            'mmStatus': self.mmStatus,
        }
    def to_dict2(self):
        return {
            'mmPath': "https://alexramval.pythonanywhere.com/api/carpeta%20de%20imagenes/carpeta%20de%20imagenes/" + self.mmPath.url[45:] if self.mmPath else None,
        }

class MultimedioPuntoTuristico(models.Model):
    mmID = models.AutoField(blank=False,verbose_name='ID', null=False, primary_key=True)
    mmPath = models.FileField(
        upload_to='carpeta de imagenes',
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'gif', 'mp4', 'webm'])]
    )
    mmDescrip = models.TextField(blank=True, verbose_name='Descripcion',null=True,max_length=255)
    puntoID = models.ForeignKey(PuntoTuristico, on_delete=models.PROTECT, blank=False, verbose_name='Punto Turistico', null=False)
    mmStatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')
    esImagen = models.IntegerField(null=False,blank=False,verbose_name='Estatus')

    def __str__(self):
        fila = "" + self.mmDescrip
        return fila
    def delete(self, using=None, keep_parents=False):
        self.mmPath.storage.delete(self.mmPath.name)
        super().delete()

class Calendario(models.Model):
    calenID = models.AutoField(blank=False, verbose_name='Id del día',null=False, primary_key=True)
    eventoID = models.ForeignKey(Evento, on_delete=models.PROTECT, blank=False,verbose_name='Evento', null=False)
    diaID = models.ForeignKey(Dia, on_delete=models.PROTECT, blank=False,verbose_name='Día', null=False)
    horarioInicio = models.TimeField(verbose_name="Horario de inicio", blank=False, null=False,default='12:00:00')
    horarioFin = models.TimeField(verbose_name="Hora del final del evento", blank=False, null=False,default='12:00:00')
    calendarioStatus = models.IntegerField(choices=status, default=1, blank=False, null=False)

    def __str__(self):
        return f"{self.horarioInicio}"
    def delete(self, using=None, keep_parents=False):
        super().delete()
    def to_dict(self):
        return {
            'id': self.calenID,
            'dia': self.diaID.to_dict(),
            'horario_inicio': self.horarioInicio.strftime('%H:%M:%S'),
            'horario_fin': self.horarioFin.strftime('%H:%M:%S')
        }
    def to_dict2(self):
        return {
            'dia': self.diaID.to_dict(),
            'horario_inicio': self.horarioInicio.strftime('%H:%M:%S'),
            'horario_fin': self.horarioFin.strftime('%H:%M:%S')
        }

class Seguidores(models.Model):
    #seguidorID = models.AutoField(primary_key=True)
    usuarioDosID = models.ForeignKey(Usuarios, on_delete=models.PROTECT, blank=False,related_name='seguidores1',verbose_name='Usuarioquesigue', null=False, default=1)
    usuarioID = models.ForeignKey(Usuarios, on_delete=models.PROTECT, blank=False,related_name='seguidores2',verbose_name='Usuarioalquesigue', null=False, default=1)

    def __str__(self):
        fila = f"{self.id}"
        return fila
    def delete(self, using=None, keep_parents=False):
        super().delete()

class ProcesoPermisos(models.Model):
    procesoPermisosID = models.AutoField(primary_key=True)
    procesoPermisoDesc = models.CharField(blank=False, verbose_name='Descripcion',null=False,max_length=40)

    def __str__(self):
        fila = "" + self.procesoPermisoDesc
        return fila
    def delete(self, using=None, keep_parents=False):
        super().delete()

class Permisos(models.Model):
    permisoID = models.AutoField(primary_key=True)
    tipousuarioid = models.ForeignKey(TipoUsuario, on_delete=models.PROTECT, blank=False,verbose_name='Tipo de Usuario', null=False, default=1)
    procesoPermisos = models.ForeignKey(ProcesoPermisos, on_delete=models.PROTECT, blank=False,verbose_name='Proceso del permiso', null=False, default=1)

    def __str__(self):
        fila = "" + self.permisoID
        return fila
    def delete(self, using=None, keep_parents=False):
        super().delete()

class MultimedioEvento(models.Model):
    imagEventosID = models.AutoField(primary_key=True)
    eventoID = models.ForeignKey(Evento, on_delete=models.PROTECT, blank=False,verbose_name='ID del evento', null=False)
    mmID = models.ForeignKey(Multimedio, on_delete=models.PROTECT, blank=False,verbose_name='ID del multimedio', null=False)
    estatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')
    def __str__(self):
        fila = "" + self.eventoID.eventoNombre
        return fila

class Actualizaciones(models.Model):
    actID = models.AutoField(primary_key=True)
    eventoID = models.ForeignKey(Evento, on_delete=models.PROTECT, blank=False,verbose_name='ID del evento', null=False)
    eventoNombre = models.CharField(verbose_name='Nombre evento', max_length=45, blank=True, null=True)
    eventoDescripExt = models.TextField(verbose_name='Descripcion extendida', max_length=255, blank=True, null=True)
    estatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')
    fechaActualizacion = models.DateTimeField(verbose_name='Fecha de Actualización', default=datetime.now)

    def __str__(self):
        fila = "Actualizacion " + self.eventoID.eventoNombre
        return fila
    
    class Meta:
        ordering = ['-fechaActualizacion']
    

class ActMultimedioEvento(models.Model):
    imagActEventosID = models.AutoField(primary_key=True)
    eventoID = models.ForeignKey(Evento, on_delete=models.PROTECT, blank=False,verbose_name='ID del evento', null=False)
    mmID = models.ForeignKey(Multimedio, on_delete=models.PROTECT, blank=False,verbose_name='ID del multimedio', null=False)
    estatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')
    fechaActualizacion = models.DateTimeField(verbose_name='Fecha de Actualización', default=datetime.now)

    def __str__(self):
        fila = "Actualizacion " + self.eventoID.eventoNombre
        return fila
    class Meta:
        ordering = ['-fechaActualizacion']

class TipoNotificaciones(models.Model):
    tipoNotiID = models.AutoField(primary_key=True)
    notiDesc = models.TextField(verbose_name='Descripcion', max_length=50, blank=False, null=False)
    tipoNotiStatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')

class Notificaciones(models.Model):
    notificID = models.AutoField(primary_key=True)
    tipoNotiID = models.ForeignKey(TipoNotificaciones, on_delete=models.PROTECT, blank=True,verbose_name='Tipo Notificacion', null=True)
    notiDesc = models.CharField(verbose_name='Descripcion', max_length=50, blank=False, null=False)
    notiDescExt = models.TextField(verbose_name='Descripcion', max_length=255, blank=False, null=False)
    notiFecha = models.DateField(verbose_name='Fecha ', blank=False, null=False)

class EnvioNotificaciones(models.Model):
    envioNotiID = models.AutoField(primary_key=True)
    notificID = models.ForeignKey(Notificaciones, on_delete=models.PROTECT, blank=False,verbose_name='Tipo Notificacion', null=False)
    usuarioID = models.ForeignKey(Usuarios, on_delete=models.PROTECT,blank=False,null=False)

class Calificaciones(models.Model):
    califID = models.AutoField(primary_key=True)
    eventoID = models.ForeignKey(Evento, on_delete=models.PROTECT, blank=False,verbose_name='ID del evento', null=False)
    usuarioID = models.ForeignKey(Usuarios, on_delete=models.PROTECT,verbose_name='ID usuario',blank=False,null=False)
    calificacion = models.IntegerField(null=False,blank=False,verbose_name='Calificacion')
    califObservacion = models.TextField(verbose_name='Descripcion', max_length=255, blank=True, null=True)

class Favoritos(models.Model):
    favoID = models.AutoField(primary_key=True)
    eventoID = models.ForeignKey(Evento, on_delete=models.PROTECT, blank=False,verbose_name='ID del evento', null=False)
    usuarioID = models.ForeignKey(Usuarios, on_delete=models.PROTECT,verbose_name='ID usuario',blank=False,null=False)
    favoritoStatus = models.IntegerField(choices=status, default=2, blank=False, null=False)

    def __str__(self):
        fila = self.eventoID.eventoNombre + " " + self.usuarioID.first_name + " " + self.usuarioID.last_name
        return fila

class PuntoFavorito(models.Model):
    puntofavoID = models.AutoField(primary_key=True)
    puntoID = models.ForeignKey(PuntoTuristico, on_delete=models.PROTECT, blank=False,verbose_name='ID del punto', null=False)
    usuarioID = models.ForeignKey(Usuarios, on_delete=models.PROTECT,verbose_name='ID usuario',blank=False,null=False)


class actualizarUbicacion(models.Model):
    ubicAc = models.AutoField(blank=False, verbose_name='Id del evento', null=False, primary_key=True)
    ubicID = models.ForeignKey(Ubicaciones, on_delete=models.PROTECT, blank=False, verbose_name='Ubicacion del evento', null=False, default=None)
    ubicNombre = models.CharField(blank=True, verbose_name='Nombre de la ubicacion', null=True, max_length=50)
    ubicDescripExt = models.TextField(blank=True, verbose_name='Descripcion extendida', null=True, max_length=255)
    ubicDir = models.CharField(blank=True, verbose_name='Direccion', null=True, max_length=100)
    ubicRef = models.CharField(blank=True, verbose_name='Referencia', null=True, max_length=100)
    ubicCol = models.CharField(blank=True, verbose_name='Colonia', null=True, max_length=100)
    ubicCd = models.CharField(blank=True, verbose_name='Ciudad', null=True, max_length=100)
    ubicEstado = models.CharField(blank=True, verbose_name='Estado', null=True, max_length=100)
    ubicContacto = models.CharField(blank=True, verbose_name='Contacto', null=True, max_length=100)
    ubicTel = models.CharField(blank=True, verbose_name='Tel', null=True, max_length=100)
    ubicCorreo = models.CharField(blank=True, verbose_name='Correo', null=True, max_length=100)
    ubicURL = models.CharField(blank=True, verbose_name='URL', null=True, max_length=100)
    mmLimite = models.IntegerField(verbose_name='Limite de multimedios', blank=True, null=False, default=10)
    mmResta = models.IntegerField(verbose_name='Multimedios restantes', blank=True, null=False, default=0)
    horario = models.CharField(blank=True, verbose_name='Horario de atención en oficinas', null=True, max_length=100)
    ubicLatitud = models.CharField(blank=True, verbose_name='Latitud', null=True, max_length=100)
    ubicLongitud = models.CharField(blank=True, verbose_name='Longitud', null=True, max_length=100)
    estatus = models.IntegerField(null=False,blank=False,choices=status,default=1,verbose_name='Estatus')
    fechaActualizacion = models.DateTimeField(verbose_name='Fecha de Actualización', default=datetime.now)
    
class ActMultimedioUbicacion(models.Model):
    imagActUbicacionID = models.AutoField(primary_key=True)
    ubicID = models.ForeignKey(Ubicaciones, on_delete=models.PROTECT, blank=False,verbose_name='Ubicacion del evento', null=False,default=None)
    mmID = models.ForeignKey(Multimedio, on_delete=models.PROTECT, blank=False,verbose_name='ID del multimedio', null=False)
    fechaActualizacion = models.DateTimeField(verbose_name='Fecha de Actualización', default=datetime.now)

    def __str__(self):
        fila = "Actualizacion: " + self.ubicID.ubicNombre
        return fila
