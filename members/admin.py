from django.contrib import admin

# Register your models here.

from members.models import *

# Register your models here.
admin.site.register(Usuarios)
#admin.site.register(CustomUser)
admin.site.register(PuntoTuristico)
admin.site.register(TipoUsuario)
admin.site.register(CategoriaTurismo)
admin.site.register(Evento)
admin.site.register(CategoriaEvento)
admin.site.register(Ubicaciones)
admin.site.register(Lugar)
admin.site.register(Dia)
admin.site.register(Multimedio)
admin.site.register(Calendario)
admin.site.register(Seguidores)
admin.site.register(ProcesoPermisos)
admin.site.register(Permisos)
admin.site.register(MultimedioEvento)
admin.site.register(Actualizaciones)
admin.site.register(ActMultimedioEvento)
admin.site.register(TipoNotificaciones)
admin.site.register(Notificaciones)
admin.site.register(EnvioNotificaciones)
admin.site.register(Calificaciones)
admin.site.register(Favoritos)
admin.site.register(PuntoFavorito)
admin.site.register(actualizarUbicacion)
admin.site.register(ActMultimedioUbicacion)

