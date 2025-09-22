#from django.contrib.auth.decorators import login_required
#from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
import logging
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views import View
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from datetime import datetime
import math
import base64
import io
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.db.models import Avg
from django.db import transaction
from django.views.generic import ListView
from django.core.files.base import ContentFile
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated,AllowAny
from .decorators import login_required, jwt_required
from .serializers import seguidoresSerializer, eventoSerializer,puntoTuristicoSerializer,ubicacionesSerializer, seguidoresSerializer, seguidores2Serializer, usuariosSerializer,eventoSerializer,favoritosSerializer,calificacionesSerializer,puntoFavoritoSerializer,multimedioPuntoSerializer,multimedio64Serializer,multimedioEventoSerializer,eventoSerializer2,diaSerializer,actualizacionesSerializer,calendarioSerializer,categoriaEventoSerializer,actUbicacionSerializer,actMultimedioUbicacionSerializer,categoriaTurismoSerializer
from rest_framework import generics

from .models import Usuarios,TipoUsuario,PuntoTuristico,CategoriaTurismo,Evento,CategoriaEvento,Ubicaciones,Dia,Multimedio,Seguidores,Calendario,ProcesoPermisos,Permisos,Favoritos,Lugar,Calificaciones,PuntoFavorito,MultimedioPuntoTuristico,MultimedioEvento,ActMultimedioEvento,ActMultimedioUbicacion,Actualizaciones,actualizarUbicacion
from .forms import usuarioForm,puntoTuristicoForm,categoriaTurismoForm,eventoForm,categoriaEventoForm,ubicacionesForm,diaForm,multimedioForm,seguidoresForm,calendarioForm,procesoPermisosForm,permisosForm,lugarForm,puntoFavoritoForm,multimedioPuntoForm,CrearMultimedioYEventoForm,multimedioForm2
import json
from django.views.decorators.csrf import csrf_exempt
from json import dumps
from decimal import Decimal
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.core.paginator import Paginator
from django.http import Http404
from django.contrib.auth import authenticate, logout
#from rest_framework.decorators import apiview

from django.contrib.auth import authenticate, login
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated

from rest_framework import serializers

from rest_framework import status

from rest_framework_simplejwt.views import TokenObtainPairView

from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework import status


from django.http import JsonResponse, HttpResponse
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.views import View
from django.shortcuts import render

from django.contrib import messages  # Importa messages

from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

URL = "https://isc.itesca.edu.mx/api/carpeta%20de%20imagenes/"
urlUsuario = "https://isc.itesca.edu.mx/api"


class getCategoriaPuntos(APIView):
    def get(self, request):
        categorias = CategoriaTurismo.objects.all()
        serializer = categoriaTurismoSerializer(categorias, many=True)
        return Response(serializer.data)

class ActualizarMultimedioUbicacionWeb(APIView):
    def post(self, request):
        ubicacion_id = request.data.get('ubicacionID')

        try:
            with transaction.atomic():
                # Buscar ActMultimedioUbicacion por ubicacion_id
                act_multimedio_ubicacion = ActMultimedioUbicacion.objects.filter(ubicID=ubicacion_id)

                # Actualizar estatus de registros antiguos en Multimedio con esa ubicacionID a 2
                Multimedio.objects.filter(ubicacionesID=ubicacion_id).update(mmStatus=2)

                # Actualizar registros en Multimedio basados en ActMultimedioUbicacion
                for act in act_multimedio_ubicacion:
                    # Asignar la nueva ubicación y estado a los registros existentes en Multimedio
                    act.mmID.ubicacionesID_id = ubicacion_id
                    act.mmID.mmStatus = 1
                    act.mmID.save()

                # Borrar registros en ActMultimedioUbicacion
                act_multimedio_ubicacion.delete()

                return JsonResponse({'message': 'Actualización exitosa'}, status=status.HTTP_200_OK)

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ActualizarMultimedioEventoWeb(APIView):
    def post(self, request):
        evento_id = request.data.get('eventoID')

        try:
            with transaction.atomic():
                # Buscar MultimedioEvento y ActMultimedioEvento por evento_id
                multimedio_eventos = MultimedioEvento.objects.filter(eventoID=evento_id)
                act_multimedio_eventos = ActMultimedioEvento.objects.filter(eventoID=evento_id)

                # Actualizar estatus de MultimedioEvento y ActMultimedioEvento a 2
                multimedio_eventos.update(estatus=2)
                act_multimedio_eventos.update(estatus=2)

                # Crear nuevos registros en MultimedioEvento basados en los registros de ActMultimedioEvento
                for act_multimedio_evento in act_multimedio_eventos:
                    nuevo_multimedio_evento = MultimedioEvento(
                        eventoID=act_multimedio_evento.eventoID,
                        mmID=act_multimedio_evento.mmID,
                        estatus=1  # Puedes ajustar este valor según tus necesidades
                    )
                    nuevo_multimedio_evento.save()

                    # Actualizar el estado de la imagen en la tabla Multimedio a 1
                    act_multimedio_evento.mmID.mmStatus = 1
                    act_multimedio_evento.mmID.save()

                # Eliminar los registros de ActMultimedioEvento
                act_multimedio_eventos.delete()

                return Response({'message': 'Multimedios actualizados con éxito'}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


#@permission_classes([AllowAny])
class ActualizarUbicacion(APIView):
    def get(self, request, ubicacionID):  
        actualizacion = actualizarUbicacion.objects.filter(ubicID=ubicacionID, estatus=1).first()

        if actualizacion:
            try:
                with transaction.atomic():
                    ubicacion = actualizacion.ubicacionID
                    ubicacion.ubicNombre = actualizacion.ubicNombre
                    ubicacion.ubicDescripExt = actualizacion.ubicDescripExt
                    ubicacion.ubicDir = actualizacion.ubicDir
                    ubicacion.ubicRef = actualizacion.ubicRef
                    ubicacion.ubicCol = actualizacion.ubicCol
                    ubicacion.ubicCd = actualizacion.ubicCd
                    ubicacion.ubicEstado = actualizacion.ubicEstado
                    ubicacion.ubicContacto = actualizacion.ubicContacto
                    ubicacion.ubicTel = actualizacion.ubicTel
                    ubicacion.ubicCorreo = actualizacion.ubicCorreo
                    ubicacion.ubicURL = actualizacion.ubicURL
                    ubicacion.mmLimite = actualizacion.mmLimite
                    ubicacion.mmResta = actualizacion.mmResta
                    ubicacion.horario = actualizacion.horario
                    ubicacion.ubicLatitud = actualizacion.ubicLatitud
                    ubicacion.ubicLongitud = actualizacion.ubicLongitud

                    ubicacion.save()

                    actualizacion.estatus = 2
                    actualizacion.save()

                # Eliminar la instancia de actualización después de la actualización exitosa
                actualizacion.delete()

                # Redirigir a la vista 'actualizarEvento' con el mismo ID
                return redirect('eventos')

            except Exception as e:
                return Response(status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return Response(status=status.HTTP_404_NOT_FOUND)

#@permission_classes([AllowAny])
class actualizarEvento(APIView):
    def get(self, request, eventoID):  
        actualizacion = Actualizaciones.objects.filter(eventoID=eventoID, estatus=1).first()

        if actualizacion:
            try:
                with transaction.atomic():
                    evento = actualizacion.eventoID
                    evento.eventoNombre = actualizacion.eventoNombre
                    evento.eventoDescripExt = actualizacion.eventoDescripExt
                    evento.EventoStatus = 1
                    evento.save()

                    actualizacion.estatus = 2
                    actualizacion.save()

                
                actualizacion.delete()

                
                return redirect('vistaEventos', eventoID=eventoID)

            except Exception as e:
                
                return Response(status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            
            return Response(status=status.HTTP_404_NOT_FOUND)



class actualizarMultimedioUbicacion(APIView):
    def post(self, request):
        multi_serializer = multimedio64Serializer(data=request.data)
        if multi_serializer.is_valid():
            multimedio = multi_serializer.save()
            ubicacion_id = request.data.get('ubicID')

            act_multimedio_ubicacion = ActMultimedioUbicacion.objects.create(
                ubicID_id=ubicacion_id,
                mmID=multimedio,
                fechaActualizacion=datetime.now()
            )

            return Response(True, status=status.HTTP_201_CREATED)
        else:
            return Response(multi_serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class editarUbicacion(APIView):
    def post(self,request):
        #ubic = Ubicaciones.objects.get(ubicID=request.data.get('ubicID'))
        #serializer = ubicacionesSerializer(ubic, many=False)
        ubicacion = actUbicacionSerializer(data=request.data)
        if ubicacion.is_valid():
            ubicacion.save()
            return Response(True, status=status.HTTP_201_CREATED)
        else:
            return Response(nuevo_datos.errors, status=status.HTTP_400_BAD_REQUEST)

class getTipoEventos(APIView):
    def get(self,request):
        tipos = CategoriaEvento.objects.all()
        serializer = categoriaEventoSerializer(tipos, many=True)
        return Response(serializer.data)

class pruebaUsuario(APIView):
    def get(self,request):
        usuarios = Usuarios.objects.all()
        serializer = usuariosSerializer(usuarios,many=True)
        return Response(serializer)



class actualizarMultimedioEvento(APIView):
    def post(self, request):
        
        multimedio_serializer = multimedio64Serializer(data=request.data)
        if not multimedio_serializer.is_valid():
            return Response(multimedio_serializer.errors)

        multimedio = multimedio_serializer.save()
        evento_id = request.data.get('eventoID')
        act_multimedio = ActMultimedioEvento.objects.create(eventoID_id=evento_id, mmID=multimedio)

        return Response(True)


'''class actualizarMultimedioEvento(APIView):
    def post(self, request):
        try:
            # Obtener los IDs de Evento y Multimedio desde la solicitud
            evento_id = request.data.get('eventoID')
            multimedio_id = request.data.get('mmID')

            # Verificar si los IDs existen
            evento = Evento.objects.get(eventoID=evento_id)
            multimedio = Multimedio.objects.get(mmID=multimedio_id)

            # Crear una nueva instancia de ActMultimedioEvento
            nuevo_act_multimedio_evento = ActMultimedioEvento()

            # Asignar los valores a las claves foráneas
            nuevo_act_multimedio_evento.eventoID = evento
            nuevo_act_multimedio_evento.mmID = multimedio

            # Guardar la instancia de ActMultimedioEvento en la base de datos
            nuevo_act_multimedio_evento.save()

            return Response({'message': 'ActMultimedioEvento creado con éxito'}, status=status.HTTP_201_CREATED)

        except Evento.DoesNotExist:
            return Response({'error': 'Evento no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        except Multimedio.DoesNotExist:
            return Response({'error': 'Multimedio no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)'''

class eliminarCalendario(APIView):
    def post(self, request):
        calendario_id = request.data.get('calenID')

        try:
            calendario = Calendario.objects.get(calenID=calendario_id)
            calendario.delete()
            return Response({'message': 'Calendario eliminado correctamente.'}, status=status.HTTP_200_OK)
        except Calendario.DoesNotExist:
            return Response({'error': 'El Calendario no existe.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': f'Error al eliminar el Calendario: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

'''class editarUbicacion(APIView):
    def post(self,request):
        ubicacion_id = request.data.get('id')
        ubicacion = Ubicaciones.objects.get(ubicID=ubicacion_id)
        nuevo_datos = ubicacionesSerializer(ubicacion,data=request.data, partial=True)
        if nuevo_datos.is_valid():
            nuevo_datos.save()
            return Response(True, status=status.HTTP_201_CREATED)
        else:
            return Response(nuevo_datos.errors, status=status.HTTP_400_BAD_REQUEST)'''


class editarEvento(APIView):
    def post(self,request):
        actualizacion = actualizacionesSerializer(data=request.data)
        if actualizacion.is_valid():
            actualizacion.save()
            return Response(True, status=status.HTTP_201_CREATED)
        else:
            return Response(actualizacion.errors, status=status.HTTP_400_BAD_REQUEST)



'''class editarEvento(APIView):
    def post(self, request):
        evento_id = request.data.get('id')
        evento = Evento.objects.get(eventoID=evento_id)  # Obtener el evento existente

        nuevo_datos = eventoSerializer(evento, data=request.data, partial=True)  # Utilizar partial=True para permitir actualizaciones parciales
        if nuevo_datos.is_valid():
            nuevo_datos.save()
            return Response(True, status=status.HTTP_201_CREATED)
        else:
            return Response(nuevo_datos.errors, status=status.HTTP_400_BAD_REQUEST)'''

class editarUsuario(APIView):
    def post(self, request):
        usuario_id = request.data.get('id')
        usuario = Usuarios.objects.get(id=usuario_id)  # Obtener el usuario existente
        nuevo_datos = usuariosSerializer(usuario, data=request.data, partial=True)  # Utilizar partial=True para permitir actualizaciones parciales
        if nuevo_datos.is_valid():
            nuevo_datos.save()
            return Response(True, status=status.HTTP_201_CREATED)
        else:
            return Response(nuevo_datos.errors, status=status.HTTP_400_BAD_REQUEST)

class crearDia(APIView):
    def post(self,request):
        dia = diaSerializer(data=request.data)
        if dia.is_valid():
            dia.save()
            return Response(dia.data['diaId'], status=status.HTTP_201_CREATED)
        else:
            return Response(dia.errors,status=status.HTTP_400_BAD_REQUEST)

class crearCalendario(APIView):
    def post(self, request):
        try:
            dia_id = request.data.get('diaID')
            dia = Dia.objects.get(diaId=dia_id)

            horario_inicio = request.data.get('horarioInicio', '12:00:00')
            horario_fin = request.data.get('horarioFin', '12:00:00')

            evento_id = request.data.get('eventoID')
            evento = Evento.objects.get(eventoID=evento_id)

            calendario = Calendario(
                eventoID=evento,
                diaID=dia,
                horarioInicio=horario_inicio,
                horarioFin=horario_fin
            )

            calendario.save()

            return Response({'message': 'Calendario creado con éxito'}, status=status.HTTP_201_CREATED)

        except Dia.DoesNotExist:
            return Response({'error': 'Día no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        except Evento.DoesNotExist:
            return Response({'error': 'Evento no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class actualizarCalendario(APIView):
    def post(self, request):
        try:
            dia_id = request.data.get('diaID')
            dia = Dia.objects.get(diaId=dia_id)

            horario_inicio = request.data.get('horarioInicio', '12:00:00')
            horario_fin = request.data.get('horarioFin', '12:00:00')

            evento_id = request.data.get('eventoID')
            evento = Evento.objects.get(eventoID=evento_id)

            # Verificar si ya existe un calendario con el evento
            calendario_existente = Calendario.objects.filter(eventoID=evento, calendarioStatus=1).first()

            if calendario_existente:
                # Si existe, cambia su estatus a 2
                calendario_existente.calendarioStatus = 2
                calendario_existente.save()

            # Crear un nuevo calendario
            calendario = Calendario(
                eventoID=evento,
                diaID=dia,
                horarioInicio=horario_inicio,
                horarioFin=horario_fin
            )
            
            calendario.save()

            return Response({'message': 'Calendario creado con éxito'}, status=status.HTTP_201_CREATED)

        except Dia.DoesNotExist:
            return Response({'error': 'Día no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        except Evento.DoesNotExist:
            return Response({'error': 'Evento no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class crearEvento(APIView):
    def post(self,request):
        evento = eventoSerializer(data=request.data)
        if evento.is_valid():
            evento.save()
            return Response(evento.data['eventoID'], status=status.HTTP_201_CREATED)
        else:
            return Response(evento.errors,status=status.HTTP_400_BAD_REQUEST)

class crearMultimedioEvento(APIView):
    def post(self,request):
        multimedio = multimedio64Serializer(data=request.data)
        if multimedio.is_valid():
            multimedio.save()
            return Response(multimedio.data, status=status.HTTP_201_CREATED)
        else:
            return Response(multimedio.errors,status=status.HTTP_400_BAD_REQUEST)

class crearMultimedioEvento2(APIView):
    def post(self, request):
        try:
            # Obtener los IDs de Evento y Multimedio desde la solicitud
            evento_id = request.data.get('eventoID')
            multimedio_id = request.data.get('mmID')

            # Verificar si los IDs existen
            evento = Evento.objects.get(eventoID=evento_id)
            multimedio = Multimedio.objects.get(mmID=multimedio_id)

            # Crear una nueva instancia de MultimedioEvento
            nuevo_multimedio_evento = MultimedioEvento()

            # Asignar los valores a las claves foráneas
            nuevo_multimedio_evento.eventoID = evento
            nuevo_multimedio_evento.mmID = multimedio

            # Guardar la instancia de MultimedioEvento en la base de datos
            nuevo_multimedio_evento.save()

            return Response({'message': 'MultimedioEvento creado con éxito'}, status=status.HTTP_201_CREATED)

        except Evento.DoesNotExist:
            return Response({'error': 'Evento no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        except Multimedio.DoesNotExist:
            return Response({'error': 'Multimedio no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class filtrarUbicaciones(APIView):
    def post(self,request):
        id = request.data.get('id')
        edo = request.data.get('estado')

        if edo == '1':
            ubicaciones = Ubicaciones.objects.filter(usuarioID=id, ubicConfirmacion=edo)
        elif edo == '2':
            ubicaciones = Ubicaciones.objects.filter(usuarioID=id, ubicConfirmacion=edo)
        elif edo == '3':
            ubicaciones = Ubicaciones.objects.filter(usuarioID=id, ubicConfirmacion=edo)
        elif edo == '4':
            ubicaciones = Ubicaciones.objects.filter(usuarioID=id)

        #ubicaciones = Ubicaciones.objects.filter(usuarioID=id)
        ubicaciones_data = []

        for ubic in ubicaciones:
            ubicacion_data = ubicacionesSerializer(ubic).data
            imagenes = []
            multi = Multimedio.objects.filter(ubicacionesID=ubic.ubicID)
            for m in multi:
                if m.esImagen == 1 and m.mmStatus == 1:
                    imagenes.append(URL + str(m.mmPath))
            ubicacion_data['imagenes'] = imagenes
            ubicaciones_data.append(ubicacion_data)

        return Response(ubicaciones_data)

'''class crearEvento(APIView):
    def post(self, request):
        # Serializar el evento
        evento_serializer = eventoSerializer(data=request.data)
        if evento_serializer.is_valid():
            evento = evento_serializer.save()

            # Obtener las imágenes de la solicitud
            imagenes = request.FILES.getlist('imagenes')

            # Guardar las imágenes en Multimedio y relacionarlas con el evento en MultimedioEvento
            for imagen in imagenes:
                multimedio = Multimedio(mmPath=imagen, esImagen=1)  # Suponiendo que todas las imágenes son imágenes, puedes ajustar esto según sea necesario
                multimedio.save()

                # Crear relación entre Multimedio y Evento en MultimedioEvento
                multimedio_evento = MultimedioEvento(eventoID=evento, mmID=multimedio)
                multimedio_evento.save()

            return Response(True, status=status.HTTP_201_CREATED)
        return Response(False, status=status.HTTP_400_BAD_REQUEST)'''


class eventosUsuario(APIView):
    def post(self, request):
        id_del_usuario = request.data.get('id')
        id_usuario = request.data.get('idUsuario')
        eventos = Evento.objects.filter(usuarioID=id_del_usuario)
        eventos_favoritos_ids = Favoritos.objects.filter(usuarioID=id_usuario,favoritoStatus=1).values_list('eventoID', flat=True)

        eventos_data = []
        for evento in eventos:
            evento_data = eventoSerializer2(evento).data
            evento_data['es_favorito'] = evento.eventoID in eventos_favoritos_ids

            imagenes = []  # Crea una nueva lista de imágenes para cada evento
            multimedio_evento = MultimedioEvento.objects.filter(eventoID=evento.eventoID)
            for mm_evento in multimedio_evento:
                mm = mm_evento.mmID
                if mm.esImagen == 1 and mm.mmStatus == 1:
                    imagenes.append(URL + str(mm.mmPath))

            multi = Multimedio.objects.filter(ubicacionesID=evento.ubicID)
            for mm_multi in multi:
                if mm_multi.esImagen == 1 and mm_multi.mmStatus == 1:
                    imagenes.append(URL + str(mm_multi.mmPath))

            evento_data['imagenes'] = imagenes  # Asigna la lista de imágenes al evento
            eventos_data.append(evento_data)

        return Response(eventos_data)



class filtrarEvento(APIView):
    def get(self, request):
        id_evento = request.data.get('id')#Filtras por categoria pero me dio flojera cambiar el nombre
        id_usuario = request.data.get('idUsuario')
        eventos = Evento.objects.filter(catID=id_evento)
        eventos_favoritos_ids = Favoritos.objects.filter(usuarioID=id_usuario,favoritoStatus=1).values_list('eventoID', flat=True)

        eventos_data = []
        for evento in eventos:
            evento_data = eventoSerializer2(evento).data
            evento_data['es_favorito'] = evento.eventoID in eventos_favoritos_ids

            # Obtener imágenes del evento
            multimedio_evento = MultimedioEvento.objects.filter(eventoID=evento.eventoID)
            imagenes = []
            for mm_evento in multimedio_evento:
                mm = mm_evento.mmID
                if mm.esImagen == 1 and mm.mmStatus == 1:
                    imagenes.append(URL + str(mm.mmPath))

            multi = Multimedio.objects.filter(ubicacionesID=evento.ubicID)
            for mm_multi in multi:
                if mm_multi.esImagen == 1 and mm_multi.mmStatus == 1:
                    imagenes.append(URL + str(mm_multi.mmPath))

            evento_data['imagenes'] = imagenes
            eventos_data.append(evento_data)

        return Response({
            'eventos': eventos_data,
        })


class filtrarPuntos(APIView):
    def get(self,request):
        puntos = PuntoTuristico.objects.all()
        serializer = puntoTuristicoSerializer(puntos,many=True)
        return Response(serializer.data)
        '''id = request.data.get('id')
        puntos = PuntoTuristico.objects.filter(puntoCatID=id)
        serializer = puntoTuristicoSerializer(puntos,many=True)
        return Response (serializer.data)'''

class getPuntosFavoritos(APIView):
    def get(self,request):
        id = request.data.get('id')
        puntos = PuntoFavorito.objects.filter(usuarioID=id).order_by('puntoNombre')
        serializer = puntoFavoritoSerializer(puntos,many=True)
        return Response (serializer.data)


class crearPuntoFavoritoAPI(APIView):
    def post(self,request):
        fav = puntoFavoritoSerializer(data=request.data)
        if fav.is_valid():
            fav.save()
            return Response(True, status=status.HTTP_201_CREATED)
        return Response({'error': fav.errors}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def calcularDistancia(request):
    data = request.data
    latitud1 = float(data.get('latitud1'))
    longitud1 = float(data.get('longitud1'))
    latitud2 = float(data.get('latitud2'))
    longitud2 = float(data.get('longitud2'))
    m = float(data.get('m'))

    R = 6371.0


    latitud1 = math.radians(latitud1)
    longitud1 = math.radians(longitud1)
    latitud2 = math.radians(latitud2)
    longitud2 = math.radians(longitud2)
    dx = latitud2 - latitud1
    dy = longitud2 - longitud1
    a = math.sin(dx / 2)**2 + math.cos(latitud1) * math.cos(latitud2) * math.sin(dy / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    distancia = R * c * 1000
    if distancia <= m:
        return Response({"resultado": True})
    else:
        return Response({"resultado": False})

#@permission_classes([AllowAny])
class crearUsuarioAPI(APIView):
    def post(self, request):
        serializer = usuariosSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class getCalificaciones(APIView):
    def get(self,request):
        data = request.data
        id = data.get('id')
        calif = Calificaciones.objects.filter(eventoID=id)
        serializer = calificacionesSerializer(calif,many=True)
        return Response(serializer.data)

class getPromedio(APIView):
    def get(self,request):
        data = request.data
        id = data.get('id')
        prom = Calificaciones.objects.filter(eventoID=id)
        total=0
        if prom.exists():
            total =0
            for c in prom:
                total += c.calificacion

        return Response(total/3)


class calificarEvento(APIView):
    def post(self,request):
        calif = calificacionesSerializer(data=request.data)
        if calif.is_valid():
            calif.save()
            return Response(True, status=status.HTTP_201_CREATED)
        return Response(False, status=status.HTTP_400_BAD_REQUEST)


class getFavoritos(APIView):
    def post(self, request):
        data = request.data
        id = data.get('id')
        favoritos = Favoritos.objects.filter(usuarioID=id,favoritoStatus=1)
        serializer = favoritosSerializer(favoritos, many=True)
        favoritos_data = serializer.data

        # Obtener detalles completos del evento para cada favorito
        for favorito_data in favoritos_data:
            evento_id = favorito_data.get('eventoID')
            evento = Evento.objects.get(eventoID=evento_id)
            evento_serializer = eventoSerializer2(evento)
            favorito_data['evento'] = evento_serializer.data

            imagenes = []  # Crear una nueva lista de imágenes para cada favorito

            multimedio_evento = MultimedioEvento.objects.filter(eventoID=evento_id)
            for mm_evento in multimedio_evento:
                mm = mm_evento.mmID
                if mm.esImagen == 1 and mm.mmStatus == 1:
                    imagenes.append(URL + str(mm.mmPath))

            multi = Multimedio.objects.filter(ubicacionesID=evento.ubicID)
            for mm_multi in multi:
                if mm_multi.esImagen == 1 and mm_multi.mmStatus == 1:
                    imagenes.append(URL + str(mm_multi.mmPath))

            favorito_data['imagenes'] = imagenes

        return Response(serializer.data, status=status.HTTP_201_CREATED)


class crearFavorito(APIView):
    def post(self, request):
        usuario_id = request.data.get('usuarioID')
        evento_id = request.data.get('eventoID')

        favorito_existente = Favoritos.objects.filter(usuarioID=usuario_id, eventoID=evento_id).first()

        if favorito_existente:          
            favorito_existente.favoritoStatus = 1 if favorito_existente.favoritoStatus == 2 else 2
            favorito_existente.save()
            return Response({'message': 'Estado del favorito actualizado'}, status=status.HTTP_200_OK)

        favorito_data = {'usuarioID': usuario_id, 'eventoID': evento_id, 'favoritoStatus': 1}
        favorito = favoritosSerializer(data=favorito_data)
        if favorito.is_valid():
            favorito.save()
            return Response({'message': 'Favorito creado con éxito'}, status=status.HTTP_201_CREATED)
        
        return Response(favorito.errors, status=status.HTTP_400_BAD_REQUEST)

class eliminarFavorito(APIView):
    def post(self, request):
        data = request.data
        usuario_id = data.get('usuarioID')
        evento_id = data.get('eventoID')
        try:
            favorito = Favoritos.objects.get(usuarioID=usuario_id, eventoID=evento_id)
            favorito.delete()
            return Response(True, status=status.HTTP_204_NO_CONTENT)
        except Favoritos.DoesNotExist:
            return Response(False, status=status.HTTP_404_NOT_FOUND)


class crearUbicacion(APIView):
    def post(self,request):
        ubicacion = ubicacionesSerializer(data=request.data)
        if ubicacion.is_valid():
            ubicacion.save()
            return Response(ubicacion.data['ubicID'], status=status.HTTP_201_CREATED)
        else:
            return Response(ubicacion.errors,status=status.HTTP_400_BAD_REQUEST)

'''class crearMultimedioUbicacion(APIView):
    def post(self, request):
        ubicacion_id = request.data.get('ubicacionesID')
        ubicacion = Ubicaciones.objects.filter(ubicID=ubicacion_id).first()
        multimedio_data = {
            'esImagen': request.data.get('esImagen'),
            'mmPath': request.data.get('mmPath'),
            'ubicacionesID': ubicacion,
        }
        multimedio_serializer = multimedio64Serializer(data=multimedio_data)

        if multimedio_serializer.is_valid():
            multimedio_serializer.save()
            return Response(True, status=status.HTTP_201_CREATED)
        else:
            return Response(multimedio_serializer.errors, status=status.HTTP_400_BAD_REQUEST)'''

class crearMultimedioUbicacion(APIView):
    def post(self, request):
        ubicacion_id = request.data.get('ubicacionesID')
        ubicacion = Ubicaciones.objects.filter(ubicID=ubicacion_id).first()
        multimedio_data = {
            'esImagen': request.data.get('esImagen'),
            'mmPath': request.data.get('mmPath'),
            'ubicacionesID': ubicacion,
        }
        multimedio_serializer = multimedio64Serializer(data=multimedio_data)

        if multimedio_serializer.is_valid():
            multimedio = multimedio_serializer.save()  # Guardar y obtener la instancia

            # Ahora puedes asignar ubicacionesID después de guardar
            multimedio.ubicacionesID = ubicacion
            multimedio.save()

            return Response(True, status=status.HTTP_201_CREATED)
        else:
            return Response(multimedio_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

'''class crearEvento(APIView):
    def post(self, request):
        evento = eventoSerializer(data=request.data)
        if evento.is_valid():
            evento.save()
            return Response(True, status=status.HTTP_201_CREATED)
        return Response(False, status=status.HTTP_400_BAD_REQUEST)'''

'''class crearUbicacion(APIView):
    def post(self, request):
        ubicacion_serializer = ubicacionesSerializer(data=request.data)
        if ubicacion_serializer.is_valid():
            ubicacion = ubicacion_serializer.save()
            imagenes = request.FILES.getlist('imagenes')
            for imagen in imagenes:
                multimedio = Multimedio(mmPath=imagen, esImagen=1, ubicacionesID=ubicacion, mmStatus=2)
                multimedio.save()
            return Response(True, status=status.HTTP_201_CREATED)
        return Response(False, status=status.HTTP_400_BAD_REQUEST)'''

'''class crearUbicacion(APIView):
    def post(self, request):
        try:
            imagenes_base64 = request.data.get('imagenes', [])
            for imagen in imagenes_base64:
                if imagen:  # Verifica que la imagen no esté vacía
                    try:
                        img = json.loads(imagen)
                        if isinstance(img, dict):  # Verifica que img sea un diccionario
                            imgstr = img.get('base64', '')
                            imagen_decodificada = base64.b64decode(imgstr)
                            imagen_io = io.BytesIO(imagen_decodificada)
                            multimedio = Multimedio()
                            multimedio.mmPath.save(nombre_archivo, ContentFile(imagen_io.getvalue()), save=True)
                            multimedio.esImagen = 1
                            multimedio.ubicacionesID = ubicacion
                            multimedio.mmStatus = 2
                            multimedio.save()
                            name = img.get('name', 'imagen_desconocida.jpg')  # Proporciona un valor predeterminado si 'name' no está presente
                            data = ContentFile(base64.b64decode(imgstr), name=name)
                        else:
                            print(f"La imagen no es un diccionario válido: {imagen}")
                    except json.JSONDecodeError:
                        print(f"La imagen no es una cadena JSON válida: {imagen}")
            return Response(True, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)'''

'''class crearUbicacion(APIView):
    def post(self, request):
        try:
            ubicacion_serializer = ubicacionesSerializer(data=request.data)
            if ubicacion_serializer.is_valid():
                imagenes_base64 = request.data.get('imagenes', [])
                for imagen in imagenes_base64:
                    # Aquí decodifica
                    format, imgstr = imagen['base64'].split(';base64,')
                    ext = format.split('/')[-1]
                    data = ContentFile(base64.b64decode(imgstr), name='temp.' + ext)
                ubicacion = ubicacion_serializer.save()
                return Response(True, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(False, status=status.HTTP_400_BAD_REQUEST)'''



'''class crearUbicacion(APIView):
    def post(self, request):
        #Aqui tomo lo que viene ubicacion y lo guardo
        #serializer_ubicacion = ubicacionesSerializer(data=request.data.get('ubicacion'))
        nombre = request.data.get('ubicNombre')  # Acceder a los datos del cuerpo de la solicitud

        return Response(nombre + "", status=status.HTTP_201_CREATED)
        if serializer_ubicacion.is_valid():
            #Aqui lo guardo
            ubicacion = serializer_ubicacion.save()
            #Aqui tomo las imagenes
            imagenes = request.data.getlist('imagenes')
            for imagen in imagenes:
                #Aqui itero y agrego ubicacionID para asi meterlo al serializer
                imagen['ubicacionesID'] = ubicacion.ubicID
                serializer_multimedio = multimedio64Serializer(data=imagen)
                if serializer_multimedio.is_valid():
                    serializer_multimedio.save()
                else:

                    return Response(serializer_multimedio.errors, status=status.HTTP_405_BAD_REQUEST)
            return Response(True, status=status.HTTP_201_CREATED)
        else:

            return Response(serializer_ubicacion.errors, status=status.HTTP_410_BAD_REQUEST)'''

'''class crearUbicacion(APIView):
    def post(self, request):
        ubicacion_serializer = ubicacionesSerializer(data=request.data)
        if ubicacion_serializer.is_valid():
            ubicacion = ubicacion_serializer.save()
            print("Logging message", flush=True)
            imagenes_base64 = request.data.getlist('imagenes')
            for imagen_base64 in imagenes_base64:
                try:
                    # Aquí decodifica
                    imagen_decodificada = base64.b64decode(imagen_base64)
                    imagen_io = io.BytesIO(imagen_decodificada)
                    nombre_archivo = 'imagen.png'
                    multimedio = Multimedio()
                    multimedio.mmPath.save(nombre_archivo, ContentFile(imagen_io.getvalue()), save=True)
                    multimedio.esImagen = 1
                    multimedio.ubicacionesID = ubicacion
                    multimedio.mmStatus = 2
                    multimedio.save()
                except Exception as e:
                    return Response({'error': multimedio.errors}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            return Response(True, status=status.HTTP_201_CREATED)
        return Response(True, status=status.HTTP_201_CREATED)'''

class getUsuario(APIView):
    def post(self, request):
        usuario = Usuarios.objects.get(id=request.data.get('id'))
        serializer = usuariosSerializer(usuario, many=False)
        # Concatenar la URL con la propiedad imagen
        imagen_url = URL + usuario.imagen.url if usuario.imagen else None
        
        # Imprimir la URL completa para pruebas
        print("URL completa:", imagen_url)
        return Response(serializer.data)


class crearSeguidor(APIView):
    def post(self, request):
        serializer = seguidoresSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(True, status=status.HTTP_201_CREATED)
        return Response(False, status=status.HTTP_400_BAD_REQUEST)

class dejarDeSeguir(APIView):
    def post(self, request):
        data = request.data
        usuario_dos_id = data.get('usuarioDosID', None)
        usuario_id = data.get('usuarioID', None)
        if usuario_dos_id is not None and usuario_id is not None:
            try:
                seguidor = Seguidores.objects.get(usuarioDosID=usuario_dos_id, usuarioID=usuario_id)
                seguidor.delete()
                return Response({'message': 'Se dejo de seguir al usuario'}, status=status.HTTP_200_OK)
            except Seguidores.DoesNotExist:
                return Response({'error': 'No estás siguiendo a este usuario'}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({'error': 'No se encontro a un usuario'}, status=status.HTTP_400_BAD_REQUEST)

class getSeguidos(APIView):
    def get(self, request):
        data = request.data
        id = data.get('id', None)
        seguidos = Seguidores.objects.filter(
            usuarioDosID__id=id
        ).distinct()
        serializer = seguidoresSerializer(seguidos, many=True)
        return Response(serializer.data)

class getSeguidores(APIView):
    def get(self, request):
        data = request.data
        id = data.get('id', None)
        seguidos = Seguidores.objects.filter(
            usuarioID__id=id
        ).distinct()
        serializer = seguidores2Serializer(seguidos, many=True)
        return Response(serializer.data)



class getEventosApi(APIView):
    def post(self, request):
        fecha_actual = datetime.now().date()
        eventos = Evento.objects.filter(
            calendario__diaID__diaFecha__gt=fecha_actual,
            EventoStatus=1,
        ).distinct()
        usuario_actual = request.user

        eventos_data = []

        for evento in eventos:
            evento_data = eventoSerializer2(evento).data
            evento_data['es_favorito'] = Favoritos.objects.filter(usuarioID=usuario_actual, eventoID=evento.eventoID,favoritoStatus=1).exists()

            imagenes = []

            multimedio_evento = MultimedioEvento.objects.filter(eventoID=evento.eventoID,estatus=1)
            for mm_evento in multimedio_evento:
                mm = mm_evento.mmID
                if mm.esImagen == 1 and mm.mmStatus == 1:
                    imagenes.append(URL + str(mm.mmPath))

            multi = Multimedio.objects.filter(ubicacionesID=evento.ubicID)
            for mm_multi in multi:
                if mm_multi.esImagen == 1 and mm_multi.mmStatus == 1:
                    imagenes.append(URL + str(mm_multi.mmPath))

            evento_data['imagenes'] = imagenes.copy()

            eventos_data.append(evento_data)

        return Response(eventos_data)


class GetPuntos(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@login_required
    #@jwt_required
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def get(self, request):
        usuario_id = request.data.get('id')
        puntos = PuntoTuristico.objects.filter(puntoStatus=1).order_by('puntoNombre')
        puntos_favoritos = PuntoFavorito.objects.filter(usuarioID=usuario_id).values_list('puntoID', flat=True)

        puntos_data = []
        for punto in puntos:
            punto_data = puntoTuristicoSerializer(punto).data
            punto_data['es_Favorito'] = punto.id in puntos_favoritos

            # Filtrar multimedios para este punto turístico con mmStatus=1
            multimedios = MultimedioPuntoTuristico.objects.filter(puntoID=punto.id, mmStatus=1)

            # Separar las rutas de los multimedios según su tipo (imagen o video)
            imagenes = []
            videos = None
            for m in multimedios:
                if m.esImagen == 1:
                    imagenes.append(URL + str(m.mmPath))
                elif m.esImagen == 2:
                    videos = (URL + str(m.mmPath))

            # Agregar las rutas separadas al diccionario de datos del punto turístico
            punto_data['imagenes'] = imagenes
            punto_data['videos'] = videos

            puntos_data.append(punto_data)

        return Response(puntos_data)

class getUsuarios(APIView):
    def get(self, request):
        usuario_id = request.data.get('id')  # Obtén el ID del usuario actual
        usuarios = Usuarios.objects.filter(usuarioStatus=1)
        seguidores_ids = Seguidores.objects.filter(usuarioDosID=usuario_id).values_list('usuarioID', flat=True) #usuarios que el usuario que inicio sesion sigue
        seguidores_ids2 = Seguidores.objects.filter(usuarioID=usuario_id).values_list('usuarioDosID', flat=True) #usuarios que le siguen
        usuarios_data = []
        for usuario in usuarios:
            usuario_data = usuariosSerializer(usuario).data
            usuario_data['sigue'] = usuario.id in seguidores_ids
            usuario_data['seguidor'] = usuario.id in seguidores_ids2
            usuarios_data.append(usuario_data)

        return Response(usuarios_data)

class InicioSesion(View):
    def get(self, request):
        # Renderiza un formulario de inicio de sesión
        return render(request, 'bienvenida/inicio_sesion.html')

    def post(self, request):
        # Obtiene las credenciales del formulario
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Autentica al usuario
        user = authenticate(request, username=username, password=password)

        print('Este es user: ', user)

        if user is not None:
            # Emite un token JWT utilizando SimpleJWT
            refresh = RefreshToken.for_user(user)
            token = {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                #'user_id': user.id,  # Agrega el ID del usuario al token
                #'username': user.username,
                #'email': user.email,
            }

            # Devuelve el token JWT como respuesta
            #return JsonResponse(token)
            return render(request, 'bienvenida/bienvenido_turismo.html')
        else:
            # Si las credenciales son incorrectas, muestra un mensaje de error
            return HttpResponse('Credenciales inválidas', status=401)


'''class Inicio(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    @api_view(['GET'])
    @authentication_classes([JWTAuthentication])
    @permission_classes([IsAuthenticated])
    #@jwt_required
    def get(self, request):
        user = request.user
        cdx = {
            'username': user.username,
            'user_id': user.id
        }
        return render(request, 'bienvenida/bienvenido_turismo.html', cdx)

    def post(self, request):
        # Si deseas permitir que esta vista sea utilizada para otros fines, puedes agregar lógica aquí.
        pass'''

#@permission_classes([AllowAny])
class Inicio(APIView):
    def get(self,request):
        return render(request, 'bienvenida/bienvenido_turismo.html')

class CustomTokenObtainPairView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            token = serializer.validated_data
            token['user_id'] = user.id
            token['username'] = user.username
            token['email'] = user.email
            token['nombre'] = user.first_name  
            token['Apellido'] = user.last_name
            usuarios_instance = Usuarios.objects.get(id=user.id)
            imagen_url = usuarios_instance.imagen.url if usuarios_instance.imagen else None
            token['imagen'] = imagen_url
            return Response(token, status=status.HTTP_200_OK)

        return Response({'detail': 'Credenciales inválidas'}, status=status.HTTP_401_UNAUTHORIZED)

class LogoutView(APIView):
    def post(self, request):
        # Aquí puedes implementar la lógica para cerrar la sesión
        # Por ejemplo, invalidar o eliminar el token
        # También puedes limpiar cualquier información de sesión adicional

        # Devuelve una respuesta exitosa
        return Response({'message': 'Sesión cerrada exitosamente'}, status=status.HTTP_200_OK)
#@api_view(['GET'])
#class GetToken(APIView):
#    def get(self, request):
#        routes = [
#            '/api/token',
#            '/api/token/refresh',
#        ]
#        return Response(routes)




# Create your views here.

#class GetToken(APIView):
#    def post(self, request):
#        username = request.POST.get('par1')
#        password = request.POST.get('par2')
#        parametros = request.POST.keys()
#        cadena = ''
#        for p in parametros:
#            cadena+=p+', '
#        user = authenticate(username=username, password=password)
#        if user is not None:
#            # Autenticación exitosa, genera un token para el usuario
#            token, _ = Token.objects.get_or_create(user=user)
#            return JsonResponse({'token': token.key})
#        else:
#            # Autenticación fallida
#            return JsonResponse({'error': 'Credenciales inválidas','parametros':cadena}, status=401)
class AccessDenied(APIView):
    #@jwt_required
    @api_view(['GET'])
    @authentication_classes([JWTAuthentication])
    @permission_classes([IsAuthenticated])
    def get(self, request):
        return Response({"detail": "Acceso denegado"}, status=status.HTTP_403_FORBIDDEN)

class GetRealidad(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@login_required
    #@jwt_required
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def get(self, request):
        puntos = PuntoTuristico.objects.filter(id__in=[2, 3, 4, 5, 6, 7,53,54],puntoStatus=1)
        #puntos_favoritos = PuntoFavorito.objects.filter(usuarioID=usuario_id).values_list('puntoID', flat=True)
        puntos_data = []
        for punto in puntos:
            punto_data = puntoTuristicoSerializer(punto).data
            multimedios = MultimedioPuntoTuristico.objects.filter(puntoID=punto.id, mmStatus=1)
            imagenes = []
            videos = None
            for m in multimedios:
                if m.esImagen == 1:
                    imagenes.append(URL + str(m.mmPath))
                elif m.esImagen == 2:
                    videos = (URL + str(m.mmPath))
            punto_data['imagenes'] = imagenes
            punto_data['videos'] = videos
            puntos_data.append(punto_data)
        return Response(puntos_data)


class filtrarPunto(APIView):
    def post(self,request):
        id = request.data.get('id')
        usuario_id = request.data.get('idUsuario')
        puntos = PuntoTuristico.objects.filter(puntoStatus=1,id=id)
        puntosFav = PuntoFavorito.objects.filter(usuarioID=usuario_id).values_list('puntoID',flat=True)
        puntos_data=[]
        for punto in puntos:
            punto_data = puntoTuristicoSerializer(punto).data
            punto_data['es_Favorito'] = punto.id in puntosFav
            puntos_data.append(punto_data)

        imagenes = []
        video = None

        multimedio = MultimedioPuntoTuristico.objects.filter(puntoID=id,mmStatus=1)
        for m in multimedio:
            if m.esImagen == 1:
                imagenes.append(URL+str(m.mmPath))
            else:
                video= (URL+str(m.mmPath))

        return Response({'punto':puntos_data,
                        'imagenes':imagenes,
                        'videos':video})



class UsuarioSerializer(serializers.Serializer):
    par1 = serializers.CharField()
    par2 = serializers.CharField(write_only=True)
    par3 = serializers.CharField()
    par4 = serializers.CharField()
    par5 = serializers.EmailField()
    par6 = serializers.CharField()

class CreaUsuario(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@jwt_required
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def post(self, request):
        serializer = UsuarioSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data["par1"]
            password = serializer.validated_data["par2"]
            nombre = serializer.validated_data["par3"]
            apellido = serializer.validated_data["par4"]
            email = serializer.validated_data["par5"]
            sexo = serializer.validated_data["par6"]

            usuario = Usuarios.objects.filter(username=username).first()
            if usuario is not None:
                response = {'creado': False}
            else:
                usuario = Usuarios(
                    first_name=nombre,
                    last_name=apellido,
                    username=username,
                    email=email,
                    genero=sexo,
                )
                usuario.set_password(password)
                usuario.save()
                response = {'creado': True}

            return JsonResponse(response)
        else:
            return JsonResponse(serializer.errors, status=400)


"""class CreaUsuario(APIView):
    def post(self, request):
        username = request.POST.get("par1")
        password = request.POST.get("par2")
        nombre = request.POST.get("par3")
        apellido = request.POST.get("par4")
        email = request.POST.get("par5")
        sexo = request.POST.get("par6")
        print(f"username = {username}")
        usuario = Usuarios.objects.filter(username=username).first()
        print(f"usuario = {usuario}")
        if usuario is not None:
            response = {'creado': False}
            return JsonResponse(response)
        usuario = Usuarios(
            first_name=nombre,
            last_name=apellido,
            username=username,
            email=email,
            genero=sexo,
        )
        usuario.save()
        usuario.set_password(password)
        usuario.save()
        response = {'creado': True}
        return JsonResponse(response)"""

def home(request):
    return render(request, 'home/index.html')

"""class Inicio(View):
    def get(self, request):
        cdx={}
        cdx= {
        'username': request.user.username,
        'user_id': request.user.id
        }
        return render(request, 'bienvenida/bienvenido_turismo.html', cdx)
    def post(self, request):
        cdx={}
        cdx= {
        'username': request.user.username,
        'user_id': request.user.id
        }
        return JsonResponse(cdx, safe=False)

def cerrarSesion(request):
    logout(request)
    return redirect('/')

def logon(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre")
        apellido = request.POST.get("apellido")
        username = request.POST.get("username")
        password = request.POST.get("password")
        usuario = Usuarios.objects.filter(username=username).first()
        if usuario:
            response = {'success': False}
            return response
        usuario = Usuarios(
            first_name=nombre,
            last_name=apellido,
            username=username
        )
        usuario.save()
        usuario.set_password(password)
        usuario.save()
        response = {'success': True}
        return response  """

#@permission_classes([AllowAny])
class Usuario(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def get(self, request):
        usuarios = Usuarios.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(usuarios, 5)
            usuarios = paginator.page(page)
        except:
            raise Http404

        busqueda = request.GET.get("Buscar")
        if busqueda:
            usuarios = Usuarios.objects.filter(
                Q(id__icontains = busqueda) |
                Q(nombre__icontains = busqueda)
            ).distinct()
        return render(request, 'inicio/usuarios.html', {'entity': usuarios,'paginator': paginator})

"""class Crear(View):
    def get(self, request):
        formulario = usuarioForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('accounts/login/?next=/turismo/')
        return render(request, 'inicio/crearUsuario.html', {'formulario': formulario})
    def post(self, request):
        formulario = usuarioForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('accounts/login/?next=/turismo/')
        return render(request, 'inicio/crearUsuario.html', {'formulario': formulario})"""

#@permission_classes([AllowAny])
class Crear(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@jwt_required
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def get(self, request):
        formulario = usuarioForm(request.POST or None, request.FILES or None)
        return render(request, 'inicio/crearUsuario.html', {'formulario': formulario})

    def post(self, request):
        formulario = usuarioForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()

            # Agrega un mensaje de éxito
            messages.success(request, 'El usuario se ha creado con éxito.')

            # Redirige al usuario a la ventana de bienvenida
            return redirect('usuarios')
        return render(request, 'inicio/crearUsuario.html', {'formulario': formulario})

class Modificar(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, id):
        usuarios = Usuarios.objects.get(id=id)
        formulario = usuarioForm(request.POST or None, request.FILES or None, instance=usuarios)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('usuarios')
        return render(request, 'inicio/modificar.html', {'formulario': formulario})
    def post(self, request, id):
        usuarios = Usuarios.objects.get(id=id)
        formulario = usuarioForm(request.POST or None, request.FILES or None, instance=usuarios)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('usuarios')
        return render(request, 'inicio/modificar.html', {'formulario': formulario})

def eventos2(request):
    return render(request, 'eventos/eventos.html')

def crearEvento2(request):
    return render(request, 'eventos/crearEvento.html')

class EliminarUsuario(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request, id):
        usuarios = Usuarios.objects.get(id=id)
        if usuarios.usuarioStatus == 1:
            usuarios.usuarioStatus=2
        else:
            usuarios.usuarioStatus=1
        usuarios.save()
        #usuarios.delete()
        return redirect('usuarios')
    def post(self, request, id):
        usuarios = Usuarios.objects.get(id=id)
        if usuarios.usuarioStatus == 1:
            usuarios.usuarioStatus=2
        else:
            usuarios.usuarioStatus=1
        usuarios.save()
        #usuarios.delete()
        return redirect('usuarios')

#@permission_classes([AllowAny])
class PuntosTuristicos(APIView):
    #@jwt_required
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        puntos = PuntoTuristico.objects.all()

        busqueda = request.GET.get("Buscar")
        if busqueda:
            puntos = PuntoTuristico.objects.filter(
                Q(id__icontains = busqueda) |
                Q(puntoNombre__icontains = busqueda) |
                Q(puntoCatID__catturdescrip__iexact = busqueda)
            ).distinct()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(puntos, 5)
            puntos = paginator.page(page)
        except:
            raise Http404
        return render(request, 'puntoTuristico/puntosTuristicos.html', {'entity': puntos,'paginator': paginator})

#LoginRequiredMixin,

class CrearPunto(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        formulario = puntoTuristicoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('puntosTuristicos')
        return render(request, 'puntoTuristico/crearPunto.html', {'formulario': formulario})
    def post(self, request):
        formulario = puntoTuristicoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('puntosTuristicos')
        return render(request, 'puntoTuristico/crearPunto.html', {'formulario': formulario})

class ModificarPunto(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request, id):
        puntos = PuntoTuristico.objects.get(id=id)
        formulario = puntoTuristicoForm(request.POST or None, request.FILES or None, instance=puntos)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('puntosTuristicos')
        return render(request, 'puntoTuristico/modificarPunto.html', {'formulario': formulario})
    def post(self, request, id):
        puntos = PuntoTuristico.objects.get(id=id)
        formulario = puntoTuristicoForm(request.POST or None, request.FILES or None, instance=puntos)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('puntosTuristicos')
        return render(request, 'puntoTuristico/modificarPunto.html', {'formulario': formulario})

class EliminarPunto(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request, id):
        puntos = PuntoTuristico.objects.get(id=id)
        if puntos.puntoStatus == 1:
            puntos.puntoStatus=2
        else:
            puntos.puntoStatus=1
        puntos.save()
        return redirect('puntosTuristicos')

class TipoPunto(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        tipoPuntos = CategoriaTurismo.objects.all()
        page = request.GET.get('page', 1)
        try:
            paginator = Paginator(tipoPuntos, 5)
            tipoPuntos = paginator.page(page)
        except:
            raise Http404
        return render(request, 'tipoPuntos/categoriaPunto.html', {'entity': tipoPuntos,'paginator': paginator})

class CrearTipoPunto(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        formulario = categoriaTurismoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('categoriaPunto')
        return render(request, 'tipoPuntos/crearTipoPunto.html', {'formulario': formulario})
    def post(self, request):
        formulario = categoriaTurismoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('categoriaPunto')
        return render(request, 'tipoPuntos/crearTipoPunto.html', {'formulario': formulario})

class ModificarTipoPunto(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request, catturid):
        tipoPuntos = CategoriaTurismo.objects.get(catturid=catturid)
        formulario = categoriaTurismoForm(request.POST or None, request.FILES or None, instance=tipoPuntos)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('categoriaPunto')
        return render(request, 'tipoPuntos/crearTipoPunto.html', {'formulario': formulario})

class EliminarTipoPunto(View):
    def get(self, request, catturid):
        tipoPuntos = CategoriaTurismo.objects.get(catturid=catturid)
        tipoPuntos.delete()
        return redirect('categoriaPunto')

#@permission_classes([AllowAny])
class Eventos(APIView):
   # authentication_classes = [TokenAuthentication]
   # permission_classes = [IsAuthenticated]
    def get(self, request):
        eventos = Evento.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(eventos, 5)
            eventos = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            eventos = Evento.objects.filter(
                Q(catID__cateventodescrip__icontains = busqueda) |
                Q(eventoNombre__icontains = busqueda)
            ).distinct()
        return render(request, 'eventos/eventos.html', {'entity': eventos,'paginator': paginator})

class CrearEvento(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request):
        formulario = eventoForm(request.POST or None, request.FILES or None)
        formulario.fields['catID'].queryset = CategoriaEvento.objects.filter(cateventostatus=1)
        formulario.fields['usuarioID'].queryset = Usuarios.objects.filter(usuarioStatus=1)
        formulario.fields['ubicID'].queryset = Ubicaciones.objects.filter(ubicStatus=1)
        if formulario.is_valid():
            formulario.save()
            return redirect('eventos')
        return render(request, 'eventos/crearEvento.html', {'formulario': formulario})
    def post(self, request):
        formulario = eventoForm(request.POST or None, request.FILES or None)
        formulario.fields['catID'].queryset = CategoriaEvento.objects.filter(cateventostatus=1)
        formulario.fields['usuarioID'].queryset = Usuarios.objects.filter(usuarioStatus=1)
        formulario.fields['ubicID'].queryset = Ubicaciones.objects.filter(ubicStatus=1)
        if formulario.is_valid():
            formulario.save()
            return redirect('eventos')
        return render(request, 'eventos/crearEvento.html', {'formulario': formulario})
        #formulario = eventoForm(request.POST or None, request.FILES or None)
        #if formulario.is_valid():
        #    formulario.save()
        #    return redirect('eventos')
        #return render(request, 'eventos/crearEvento.html', {'formulario': formulario})

class ModificarEventos(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, eventoID):
        eventos = Evento.objects.get(eventoID=eventoID)
        formulario = eventoForm(request.POST or None, request.FILES or None, instance=eventos)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('eventos')
        return render(request, 'eventos/modificarEvento.html', {'formulario': formulario})
    def post(self, request, eventoID):
        eventos = Evento.objects.get(eventoID=eventoID)
        formulario = eventoForm(request.POST or None, request.FILES or None, instance=eventos)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('eventos')
        return render(request, 'eventos/modificarEvento.html', {'formulario': formulario})

class EliminarEventos(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, eventoID):
        eventos = Evento.objects.get(eventoID=eventoID)
        if eventos.EventoConfirmado == 1:
            eventos.EventoConfirmado = 2
        else:
            eventos.EventoConfirmado= 1
        eventos.save()
        #eventos.delete()
        return redirect('eventos')
    #
class TipoEvento(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        tipoEventos = CategoriaEvento.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(tipoEventos, 5)
            tipoEventos = paginator.page(page)
        except:
            raise Http404
        return render(request, 'tipoEventos/categoriaEvento.html', {'entity': tipoEventos,'paginator': paginator})

class CrearTipoEvento(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request):
        formulario = categoriaEventoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('categoriaEvento')
        return render(request, 'tipoEventos/crearTipoEvento.html', {'formulario': formulario})
    def post(self, request):
        formulario = categoriaEventoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('categoriaEvento')
        return render(request, 'tipoEventos/crearTipoEvento.html', {'formulario': formulario})

class ModificarTipoEvento(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, cateventoid):
        tipoEventos = CategoriaEvento.objects.get(cateventoid=cateventoid)
        formulario = categoriaEventoForm(request.POST or None, request.FILES or None, instance=tipoEventos)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('categoriaEvento')
        return render(request, 'tipoEventos/modificarTipoEvento.html', {'formulario': formulario})

class EliminarTipoEvento(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, cateventoid):
        tipoEvento = CategoriaEvento.objects.get(cateventoid=cateventoid)
        if tipoEvento.cateventostatus == 1:
            tipoEvento.cateventostatus=2
        else:
            tipoEvento.cateventostatus=1
        tipoEvento.save()
        #tipoEvento.delete()
        return redirect('categoriaEvento')
    #

class ObtenerUsuarioID(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request, id):

        usuarios = Usuarios.objects.get(id=id)
        dicci = f'{{"name" : {usuarios.nombre}, "Correo" : {usuarios.correo}}}'
        #a = json.dumps(dicci)
        return HttpResponse(json.dumps(dicci),content_type="application/json")
        #return HttpResponse(dicci)

class MostrarPuntosTuristicos(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        informacion = PuntoTuristico.objects.all()
        diccionario = [model for model in informacion.values()]
        for t in diccionario:
            cadena = t['url']
            t['url'] = URL + cadena[20:]
        return HttpResponse(json.dumps(diccionario),content_type="application/json")

class MostrarUsuarios(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        informacion = Usuarios.objects.all()
        diccionario = [model for model in informacion.values()]
        return HttpResponse(json.dumps(diccionario),content_type="application/json")

class MostrarEvento(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request):
        informacion = Evento.objects.all()
        diccionario = [model for model in informacion.values()]
        return HttpResponse(json.dumps(diccionario),content_type="application/json")

class MostrarTipoUsuario(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        informacion = TipoUsuario.objects.all()
        diccionario = [model for model in informacion.values()]
        return HttpResponse(json.dumps(diccionario),content_type="application/json")

class FiltrarPuntoTuristico(View):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request, id):
        tipo = PuntoTuristico.objects.filter(puntoCatID=id)
        dicci = [model for model in tipo.values()]
        for t in dicci:
            cadena = t['url']
            t['url'] = URL + cadena[20:]
        return HttpResponse(json.dumps(dicci),content_type="application/json")

class GetUbicacion(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, ubicID):
        ubicacion = get_object_or_404(Ubicaciones, ubicID=ubicID, ubicStatus=1)
        multimedia = Multimedio.objects.filter(ubicacionesID=ubicacion, mmStatus=1)
        data = {
            'ubicacion': ubicacion.to_dict(),
            'multimedia': [m.to_dict() for m in multimedia]
        }
        return JsonResponse(data, safe=False)

class GetTodasUbicaciones(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        ubicaciones = Ubicaciones.objects.filter(ubicStatus=1)
        data = []
        for ubicacion in ubicaciones:
            multimedia = Multimedio.objects.filter(ubicacionesID=ubicacion, mmStatus=1, ubicacionesID__ubicStatus=1)
            ubicacion_data = ubicacion.to_dict()
            multimedia_data = [m.to_dict() for m in multimedia]
            data.append({
                'ubicacion': ubicacion_data,
                'multimedia': multimedia_data
            })
        return JsonResponse(data, safe=False)

'''class GetFavoritos(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, idUsuario):
        try:
            favoritos = Favoritos.objects.filter(usuarioID=idUsuario)
            ubicaciones = [fav.ubicacion for fav in favoritos]
            data = {
                'success': True,
                'ubicaciones': [ubicacion.to_dict() for ubicacion in ubicaciones]
            }
        except Favoritos.DoesNotExist:
            data = {'success': False, 'message': 'El usuario no tiene favoritos'}
        return JsonResponse(data)

class ChangeFavoritos(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, idUsuario, idUbicacion):
        try:
            favorito = Favoritos.objects.get(usuarioID=idUsuario, ubicacion=idUbicacion)
            favorito.estado = not favorito.estado  # Cambiar el estado
            favorito.save()  # Guardar el objeto modificado
            return JsonResponse({'success': True})
        except Favoritos.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'No existe'})'''

class GetEventos3(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request):
        eventos = Evento.objects.filter(EventoConfirmado=1, EventoStatus=1)
        data = []
        for evento in eventos:
            ubicaciones = Ubicaciones.objects.filter(evento=evento, ubicStatus=1)
            evento_data = evento.to_dict()
            ubicaciones_data = [ubicacion.to_dict() for ubicacion in ubicaciones]
            data.append({
                'Evento': evento_data,
                'Ubicaciones': ubicaciones_data
            })
        return JsonResponse(data, safe=False)


class GetEventos(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    def get(self, request):
        eventos = Evento.objects.filter(EventoConfirmado=1, EventoStatus=1)
        data = []
        for t in eventos:
            eventodic = t.to_dict2()
            data.append(eventodic)
        return JsonResponse(data,safe=False)



class GetEventos2(APIView):
    def get(self, request):
        eventos = Evento.objects.filter(EventoConfirmado=1, EventoStatus=1)
        data=[]
        for p in eventos:
            latitud_decimal = round(float(p.ubicID.ubicLatitud), 5)
            longitud_decimal = round(float(p.ubicID.ubicLongitud), 5)
            info = {
                'id': p.eventoID,
                'nombre': p.eventoNombre,
                'latitud': latitud_decimal,
                'longitud': longitud_decimal,
            }
            data.append(info)
        return JsonResponse(data,safe=False)

class GetUbic(APIView):
    def get(self, request):
        ubic = Ubicaciones.objects.filter(ubicStatus=1)
        data=[]
        for u in ubic:
            info ={
                'key':u.ubicID,
                'value':u.ubicNombre,
                }
            data.append(info)
        return JsonResponse(data,safe=False)

class GetCategoriaEventos(APIView):
    def get(self, request):
        catE = CategoriaEvento.objects.filter(cateventostatus=1)
        data=[]
        for c in catE:
            info={
                'key':c.cateventoid,
                'value':c.cateventodescrip,
                }
            data.append(info)
        return JsonResponse(data,safe=False)




@csrf_exempt
class CrearEventos(APIView):
    def get(self, request):
        if request.method == 'POST':
            evento_json = json.loads(request.body)

            evento_nombre = evento_json.get('nombre')
            evento_descripcion = evento_json.get('descripcion')
            evento_url_ventas = evento_json.get('urlV')
            categoria_id = evento_json.get('catID')
            usuario_id = evento_json.get('usuarioID')
            ubicacion_id = evento_json.get('ubicacionID')


            categoria = CategoriaEvento.objects.get(cateventoid=categoria_id)
            usuario = Usuarios.objects.get(id=usuario_id)
            ubicacion = Ubicaciones.objects.get(ubicID=ubicacion_id)


            evento = Evento(
                eventoNombre=evento_nombre,
                eventoDescripExt=evento_descripcion,
                eventoURLVentas=evento_url_ventas,
                catID=categoria,
                usuarioID=usuario,
                ubicID=ubicacion,
                EventoConfirmado=4,
                EventoStatus=2,
            )


            try:
                evento.save()
                response = {'success': True}
            except Exception as e:
                print(e)
                response = {'success': False}

            return JsonResponse(response)

        else:
            response = {'error': 'Método HTTP no permitido'}
            return JsonResponse(response, status=405)

"""def login(request):
    if request.method == 'POST':
        username = request.POST.get('login')
        password = request.POST.get('password')

        usuario = authenticate(request, login=username, password=password)

        if usuario is not None:
            return JsonResponse({'success': True})
        else:
            return JsonResponse({'success': False})

    else:
        response = {'error': 'Método HTTP no permitido'}
        return JsonResponse(response, status=405)"""





########################################################################################################################################################################################
class Ubicacion(View):
    def get(self, request):
        ubicaciones = Ubicaciones.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(ubicaciones, 5)
            ubicaciones = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            ubicaciones = Ubicaciones.objects.filter(
                Q(ubicCd = busqueda) |
                Q(ubicNombre = busqueda) |
                Q(ubicEstado__icontains = busqueda)
            ).distinct()
        return render(request, 'eventos/ubicacion/ubicaciones.html', {'entity': ubicaciones,'paginator': paginator})

class CrearUbicacion(View):
    def get(self, request):
        formulario = ubicacionesForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('ubicaciones')
        return render(request, 'eventos/ubicacion/crearUbicaciones.html', {'formulario': formulario})
    def post(self, request):
        formulario = ubicacionesForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('ubicaciones')
        return render(request, 'eventos/ubicacion/crearUbicaciones.html', {'formulario': formulario})

class ModificarUbicacion(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, ubicID):
        ubicaciones = Ubicaciones.objects.get(ubicID=ubicID)
        formulario = ubicacionesForm(request.POST or None, request.FILES or None, instance=ubicaciones)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('ubicaciones')
        return render(request, 'eventos/ubicacion/crearUbicaciones.html', {'formulario': formulario})
    def post(self, request, ubicID):
        ubicaciones = Ubicaciones.objects.get(ubicID=ubicID)
        formulario = ubicacionesForm(request.POST or None, request.FILES or None, instance=ubicaciones)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('ubicaciones')
        return render(request, 'eventos/ubicacion/crearUbicaciones.html', {'formulario': formulario})

class EliminarUbicacion(View):
    def get(self, request, ubicID):
        ubicaciones = Ubicaciones.objects.get(ubicID=ubicID)
        if ubicaciones.ubicStatus == 1:
            ubicaciones.ubicStatus = 2
        else:
            ubicaciones.ubicStatus = 1
        ubicaciones.save()
        #ubicaciones.delete()
        return redirect('ubicaciones')

class Dias(View):
    def get(self, request):
        dia = Dia.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(dia, 5)
            dia = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            try:
                dia = Dia.objects.filter(Q(diaStatus=int(busqueda))).distinct()
            except ValueError:
                # Si el usuario ingresó un valor que no se puede convertir a entero, devuelve todos los objetos
                if busqueda.lower() == 'activo':
                    dia = dia.filter(diaStatus=1)
                elif busqueda.lower() == 'inactivo':
                    dia = dia.filter(diaStatus=2)
                else:
                    dia = Dia.objects.all()
        return render(request, 'eventos/Dia/dia.html', {'entity': dia,'paginator': paginator})


class CrearDia(View):
    def get(self, request):
        formulario = diaForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('dia')
        return render(request, 'eventos/Dia/crearDia.html', {'formulario': formulario})
    def post(self, request):
        formulario = diaForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('dia')
        return render(request, 'eventos/Dia/crearDia.html', {'formulario': formulario})

class EliminarDia(View):
    def get(self, request,diaId):
        dia = Dia.objects.get(diaId=diaId)
        if dia.diaStatus == 1:
            dia.diaStatus = 2
        else:
            dia.diaStatus = 1
        dia.save()
        #ubicaciones.delete()
        return redirect('dia')

class Multimedios(View):
    def get(self, request):
        multimedio = Multimedio.objects.exclude(ubicacionesID=None)
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(multimedio, 5)
            multimedio = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            if busqueda.lower() == 'activo':
                status_busqueda = (1,)
            elif busqueda.lower() == 'inactivo':
                status_busqueda = (2,)
            else:
                status_busqueda = ()
            multimedio = Multimedio.objects.filter(
                Q(ubicacionesID__ubicNombre__icontains=busqueda) |
                Q(mmStatus__in=status_busqueda)
            ).distinct()
        return render(request, 'eventos/multimedio/multimedio.html', {'entity': multimedio,'paginator': paginator})


class CrearMultimedio(View):
    def get(self, request):
        formulario = multimedioForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            multimedio = formulario.save(commit=False) # Obtener instancia del modelo sin guardar en BD
            archivo = formulario.cleaned_data['mmPath'] # Obtener archivo validado

            # Verificar si el archivo es imagen o video
            if archivo.name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
                multimedio.esImagen = 1
            elif archivo.name.endswith(('.mp4', '.webm')):
                multimedio.esImagen = 2

            multimedio.save() # Guardar instancia del modelo en BD
            return redirect('multimedio')
        return render(request, 'eventos/multimedio/crearMultimedio.html', {'formulario': formulario})
    def post(self, request):
        formulario = multimedioForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            multimedio = formulario.save(commit=False) # Obtener instancia del modelo sin guardar en BD
            archivo = formulario.cleaned_data['mmPath'] # Obtener archivo validado

            # Verificar si el archivo es imagen o video
            if archivo.name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
                multimedio.esImagen = 1
            elif archivo.name.endswith(('.mp4', '.webm')):
                multimedio.esImagen = 2

            multimedio.save() # Guardar instancia del modelo en BD
            return redirect('multimedio')
        return render(request, 'eventos/multimedio/crearMultimedio.html', {'formulario': formulario})

class ModificarMultimedio(View):
    def get(self, request,mmID):
        multimedio = Multimedio.objects.get(mmID=mmID)
        formulario = multimedioForm(request.POST or None, request.FILES or None, instance=multimedio)
        if formulario.is_valid() and request.POST:
            # Obtener el tipo de archivo del nuevo archivo cargado
            nuevo_archivo = formulario.cleaned_data.get('mmPath')
            tipo_archivo = '1' if str(nuevo_archivo).lower().endswith(('.png', '.jpg', '.jpeg', '.gif')) else '2'

            # Actualizar el valor de esImagen
            formulario.instance.esImagen = tipo_archivo

            # Guardar el formulario
            formulario.save()

            return redirect('multimedio')
        return render(request, 'eventos/multimedio/crearMultimedio.html', {'formulario': formulario})
    def post(self, request,mmID):
        multimedio = Multimedio.objects.get(mmID=mmID)
        formulario = multimedioForm(request.POST or None, request.FILES or None, instance=multimedio)
        if formulario.is_valid() and request.POST:
            # Obtener el tipo de archivo del nuevo archivo cargado
            nuevo_archivo = formulario.cleaned_data.get('mmPath')
            tipo_archivo = '1' if str(nuevo_archivo).lower().endswith(('.png', '.jpg', '.jpeg', '.gif')) else '2'

            # Actualizar el valor de esImagen
            formulario.instance.esImagen = tipo_archivo

            # Guardar el formulario
            formulario.save()

            return redirect('multimedio')
        return render(request, 'eventos/multimedio/crearMultimedio.html', {'formulario': formulario})

class EliminarMultimedio(View):
    def get(self, request,mmID):
        multimedio = Multimedio.objects.get(mmID=mmID)
        if multimedio.mmStatus == 1:
            multimedio.mmStatus=2
        else:
            multimedio.mmStatus=1
        multimedio.save()
        #multimedio.delete()
        return redirect('multimedio')

class multimediospunto(ListView):
    model = MultimedioPuntoTuristico
    template_name = 'puntoTuristico/MultimedioPunto/multimedioPunto.html'
    context_object_name = 'entity'
    paginate_by = 5

    def get_queryset(self):
        queryset = MultimedioPuntoTuristico.objects.all()
        busqueda = self.request.GET.get("Buscar")

        if busqueda:
            if busqueda.lower() == 'activo':
                status_busqueda = (1,)
            elif busqueda.lower() == 'inactivo':
                status_busqueda = (2,)
            else:
                status_busqueda = ()

            queryset = queryset.filter(
                Q(puntoID__id__icontains=busqueda) |
                Q(mmStatus__in=status_busqueda)
            ).distinct()
        return queryset

class CrearMultimedioPuntos(View):
    def get(self, request):
        formulario = multimedioPuntoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            multimedio = formulario.save(commit=False) # Obtener instancia del modelo sin guardar en BD
            archivo = formulario.cleaned_data['mmPath'] # Obtener archivo validado

            # Verificar si el archivo es imagen o video
            if archivo.name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
                multimedio.esImagen = 1
            elif archivo.name.endswith(('.mp4', '.webm')):
                multimedio.esImagen = 2

            multimedio.save() # Guardar instancia del modelo en BD
            return redirect('multimediospunto')
        return render(request, 'puntoTuristico/MultimedioPunto/crearMultimedioPunto.html', {'formulario': formulario})
    def post(self, request):
        formulario = multimedioPuntoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            multimedio = formulario.save(commit=False) # Obtener instancia del modelo sin guardar en BD
            archivo = formulario.cleaned_data['mmPath'] # Obtener archivo validado

            # Verificar si el archivo es imagen o video
            if archivo.name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
                multimedio.esImagen = 1
            elif archivo.name.endswith(('.mp4', '.webm')):
                multimedio.esImagen = 2

            multimedio.save() # Guardar instancia del modelo en BD
            return redirect('multimediospunto')
        return render(request, 'puntoTuristico/MultimedioPunto/crearMultimedioPunto.html', {'formulario': formulario})

class ModificarMultimedioPunto(View):
    def get(self, request,mmID):
        multimedio = MultimedioPuntoTuristico.objects.get(mmID=mmID)
        formulario = multimedioPuntoForm(request.POST or None, request.FILES or None, instance=multimedio)
        if formulario.is_valid() and request.POST:
            # Obtener el tipo de archivo del nuevo archivo cargado
            nuevo_archivo = formulario.cleaned_data.get('mmPath')
            tipo_archivo = '1' if str(nuevo_archivo).lower().endswith(('.png', '.jpg', '.jpeg', '.gif')) else '2'

            # Actualizar el valor de esImagen
            formulario.instance.esImagen = tipo_archivo

            # Guardar el formulario
            formulario.save()

            return redirect('multimediospunto')
        return render(request, 'puntoTuristico/MultimedioPunto/modificarMultimedioPunto.html', {'formulario': formulario})
    def post(self, request,mmID):
        multimedio = MultimedioPuntoTuristico.objects.get(mmID=mmID)
        formulario = multimedioPuntoForm(request.POST or None, request.FILES or None, instance=multimedio)
        if formulario.is_valid() and request.POST:
            # Obtener el tipo de archivo del nuevo archivo cargado
            nuevo_archivo = formulario.cleaned_data.get('mmPath')
            tipo_archivo = '1' if str(nuevo_archivo).lower().endswith(('.png', '.jpg', '.jpeg', '.gif')) else '2'

            # Actualizar el valor de esImagen
            formulario.instance.esImagen = tipo_archivo

            # Guardar el formulario
            formulario.save()

            return redirect('multimediospunto')
        return render(request, 'puntoTuristico/MultimedioPunto/modificarMultimedioPunto.html', {'formulario': formulario})

class EliminarMultimedioPunto(View):
    def get(self, request,mmID):
        multimedio = MultimedioPuntoTuristico.objects.get(mmID=mmID)
        if multimedio.mmStatus == 1:
            multimedio.mmStatus=2
        else:
            multimedio.mmStatus=1
        multimedio.save()
        #multimedio.delete()
        return redirect('multimediospunto')

class Seguidor(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request):
        seguidores = Seguidores.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(seguidores, 5)
            seguidores = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            seguidores = Seguidores.objects.filter(
                Q(usuarioDosID__nombre__iexact = busqueda) |
                Q(usuarioID__nombre__iexact = busqueda)
            ).distinct()
        return render(request, 'inicio/seguidores/seguidores.html', {'entity': seguidores,'paginator': paginator})

class CrearSeguidores(View):
    def get(self, request):
        formulario = seguidoresForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('seguidores')
        return render(request, 'inicio/seguidores/crearSeguidores.html', {'formulario': formulario})
    def post(self, request):
        formulario = seguidoresForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('seguidores')
        return render(request, 'inicio/seguidores/crearSeguidores.html', {'formulario': formulario})

class EliminarSeguidores(View):
    def get(self, request,seguidorID):
        seguidores = Seguidores.objects.get(seguidorID=seguidorID)
        seguidores.delete()
        return redirect('seguidores')

class Calendarios(APIView):
    def get(self, request):
        calendario = Calendario.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(calendario, 5)
            calendario = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            calendario = Calendario.objects.filter(
                Q(ubicCd = busqueda) |
                Q(ubicNombre = busqueda) |
                Q(ubicEstado__icontains = busqueda)
            ).distinct()
        return render(request, 'eventos/calendario/calendario.html', {'entity': calendario,'paginator': paginator})



class CrearCalendario(View):
    def get(self, request):
        formulario = calendarioForm(request.POST or None, request.FILES or None)
        formulario.fields['diaID'].queryset = Dia.objects.filter(diaStatus=1)
        formulario.fields['eventoID'].queryset = Evento.objects.filter(EventoStatus=1, EventoConfirmado=1)
        dias_activos = Dia.objects.filter(diaStatus=1)
        eventos_activos = Evento.objects.filter(EventoStatus=1, EventoConfirmado=1)
        if formulario.is_valid():
            formulario.save()
            return redirect('calendario')
        return render(request, 'eventos/calendario/crearCalendario.html', {'formulario': formulario, 'dias': dias_activos, 'eventos': eventos_activos})
    def post(self, request):
        formulario = calendarioForm(request.POST or None, request.FILES or None)
        formulario.fields['diaID'].queryset = Dia.objects.filter(diaStatus=1)
        formulario.fields['eventoID'].queryset = Evento.objects.filter(EventoStatus=1, EventoConfirmado=1)
        dias_activos = Dia.objects.filter(diaStatus=1)
        eventos_activos = Evento.objects.filter(EventoStatus=1, EventoConfirmado=1)
        if formulario.is_valid():
            formulario.save()
            return redirect('calendario')
        return render(request, 'eventos/calendario/crearCalendario.html', {'formulario': formulario, 'dias': dias_activos, 'eventos': eventos_activos})

class ModificarCalendario(View):
    def get(self, request,calenID):
        calendario = Calendario.objects.get(calenID=calenID)
        formulario = calendarioForm(request.POST or None, request.FILES or None, instance=calendario)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('calendario')
        return render(request, 'eventos/calendario/modificarCalendario.html', {'formulario': formulario})
    def post(self, request,calenID):
        calendario = Calendario.objects.get(calenID=calenID)
        formulario = calendarioForm(request.POST or None, request.FILES or None, instance=calendario)
        if formulario.is_valid() and request.POST:
            formulario.save()
            return  redirect('calendario')
        return render(request, 'eventos/calendario/modificarCalendario.html', {'formulario': formulario})

class EliminarCalendario(View):
    def get(self, request,calenID):
        calendario = Calendario.objects.get(calenID=calenID)
        calendario.delete()
        return redirect('calendario')


class Procesopermisos(View):
    def get(self, request):
        procesoPermisos = ProcesoPermisos.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(procesoPermisos, 5)
            procesoPermisos = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            procesoPermisos = ProcesoPermisos.objects.filter(
                Q(procesoPermisoDesc__icontains = busqueda)
            ).distinct()
        return render(request, 'inicio/Proceso/procesoPermisos.html', {'entity': procesoPermisos,'paginator': paginator})

class CrearProcesoPermisos(View):
    def get(self, request):
        formulario = procesoPermisosForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('procesoPermisos')
        return render(request, 'inicio/Proceso/crearProcesoPermisos.html', {'formulario': formulario})

class EliminarProcesoPermisos(View):
    def get(self, request,procesoPermisosID):
        procesoPermisos = ProcesoPermisos.objects.get(procesoPermisosID= procesoPermisosID)
        procesoPermisos.delete()
        return redirect('procesoPermisos')

class Permiso(View):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request):
        permisos = Permisos.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(permisos, 5)
            permisos = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            permisos = Permisos.objects.filter(
                Q(permisoID__icontains = busqueda) |
                Q(procesoPermisos__icontains = busqueda) |
                Q(tipousuarioid__tipousuariodescripcion__iexact = busqueda)
            ).distinct()
        return render(request, 'inicio/permisos/permisos.html', {'entity': permisos,'paginator': paginator})

class CrearPermisos(View):
    def get(self, request):
        formulario = permisosForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('permisos')
        return render(request, 'inicio/permisos/crearPermisos.html', {'formulario': formulario})

class EliminarPermisos(View):
    def get(self, request,permisoID):
        permisos = Permisos.objects.get(permisoID = permisoID)
        permisos.delete()
        return redirect('permisos')

class Lugares(View):
    def get(self, request):
        lugares = Lugar.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(lugares, 5)
            lugares = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            lugares = Lugar.objects.filter(
                Q(permisoID__icontains = busqueda) |
                Q(procesoPermisos__icontains = busqueda) |
                Q(tipousuarioid__tipousuariodescripcion__iexact = busqueda)
            ).distinct()
        return render(request, 'eventos/lugares/lugares.html', {'entity': lugares,'paginator': paginator})

class CrearLugares(View):
    def get(self, request):
        formulario = lugarForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            formulario.save()
            return redirect('lugares')
        return render(request, 'eventos/lugares/crearLugar.html', {'formulario': formulario})

class favoritos(View):
    def get(self, request):
        favorito = Favoritos.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(favorito, 5)
            favorito = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            favorito = Favoritos.objects.filter(
                Q(usuarioID = busqueda) |
                Q(eventoID = busqueda)
            ).distinct()
        return render(request, 'favoritos/favoritos.html', {'entity': favorito,'paginator': paginator})

class puntoFavorito(View):
    def get(self, request):
        favorito = PuntoFavorito.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(favorito, 5)
            favorito = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            favorito = PuntoFavorito.objects.filter(
                Q(usuarioID = busqueda) |
                Q(puntoID = busqueda)
            ).distinct()
        return render(request, 'favoritos/puntoFavorito.html', {'entity': puntoFavorito,'paginator': paginator})

class crearPuntoFavorito(APIView):
    def post(self,request):
        pfavorito = puntoFavoritoSerializer(data=request.data)
        if pfavorito.is_valid():
            pfavorito.save()
            return Response(True, status=status.HTTP_201_CREATED)
        return Response(False, status=status.HTTP_400_BAD_REQUEST)

class eliminarPuntoFavorito(APIView):
    def post(self, request):
        data = request.data
        usuario_id = data.get('usuarioID')
        punto_id = data.get('puntoID')
        try:
            pfavorito = PuntoFavorito.objects.get(usuarioID=usuario_id, puntoID=punto_id)
            pfavorito.delete()
            return Response(True, status=status.HTTP_204_NO_CONTENT)
        except PuntoFavorito.DoesNotExist:
            return Response(False, status=status.HTTP_404_NOT_FOUND)

'''class aaa(APIView):
    def post(self, request):
        serializer_ubicacion = ubicacionesSerializer(data=request.data.get('ubicacion'))
        if serializer_ubicacion.is_valid():
            ubicacion = serializer_ubicacion.save()

            imagenes = request.data.getlist('imagenes')
            for imagen in imagenes:
                # Agregar el campo ubicID a cada imagen
                imagen['ubicID'] = ubicacion.ubicID
                serializer_multimedio = multimedio64Serializer(data=imagen)

                if serializer_multimedio.is_valid():
                    serializer_multimedio.save()
                else:
                    # Manejar errores de serializer_multimedio
                    return Response(serializer_multimedio.errors, status=status.HTTP_400_BAD_REQUEST)

            return Response(True, status=status.HTTP_201_CREATED)
        else:
            # Manejar errores de serializer_ubicacion
            return Response(serializer_ubicacion.errors, status=status.HTTP_400_BAD_REQUEST)'''


class MultimediosEvento(View):
    def get(self, request):
        multimedio = MultimedioEvento.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(multimedio, 5)
            multimedio = paginator.page(page)
        except:
            raise Http404
        busqueda = request.GET.get("Buscar")
        if busqueda:
            if busqueda.lower() == 'activo':
                status_busqueda = (1,)
            elif busqueda.lower() == 'inactivo':
                status_busqueda = (2,)
            else:
                status_busqueda = ()
            multimedio = Multimedio.objects.filter(
                Q(ubicacionesID__ubicNombre__icontains=busqueda) |
                Q(mmStatus__in=status_busqueda)
            ).distinct()
        return render(request, 'eventos/multimedio/multimedioEventos.html', {'entity': multimedio,'paginator': paginator})

class EliminarMultimedioEvento(View):
    def get(self, request, imagEventosID):
        multimedia_evento = MultimedioEvento.objects.get(imagEventosID=imagEventosID)
        multi = multimedia_evento.mmID

        if multimedia_evento.estatus == 1:
            multimedia_evento.estatus=2
            multi.mmStatus=2
        elif multimedia_evento.estatus == 2:
            multimedia_evento.estatus=1
            multi.mmStatus=1

        multimedia_evento.save()
        multi.save()
        return redirect('MultimediosEvento')

class CrearMultimedioYEventoView(View):
    def get(self, request):
        formulario = CrearMultimedioYEventoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            multimedio = formulario.save(commit=False) # Obtener instancia del modelo sin guardar en BD
            archivo = formulario.cleaned_data['mmPath'] # Obtener archivo validado

            # Verificar si el archivo es imagen o video
            if archivo.name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
                multimedio.esImagen = 1
            elif archivo.name.endswith(('.mp4', '.webm')):
                multimedio.esImagen = 2

            multimedio.save() # Guardar instancia del modelo en BD
            return redirect('MultimediosEvento')
        return render(request, 'eventos/multimedio/crearMultimedioYEvento.html', {'formulario': formulario})
    def post(self, request):
        formulario = CrearMultimedioYEventoForm(request.POST or None, request.FILES or None)
        if formulario.is_valid():
            multimedio = formulario.save(commit=False) # Obtener instancia del modelo sin guardar en BD
            archivo = formulario.cleaned_data['mmPath'] # Obtener archivo validado

            # Verificar si el archivo es imagen o video
            if archivo.name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
                multimedio.esImagen = 1
            elif archivo.name.endswith(('.mp4', '.webm')):
                multimedio.esImagen = 2

            multimedio.save() # Guardar instancia del modelo en BD
            return redirect('MultimediosEvento')
        return render(request, 'eventos/multimedio/crearMultimedioYEvento.html', {'formulario': formulario})

class ModificarMultimedioEvento(View):
    template_name = 'eventos/multimedio/modificarMultimedioEvento.html'
    form_class = multimedioForm2

    def get(self, request, imagEventosID):
        multimedio_evento = MultimedioEvento.objects.get(imagEventosID=imagEventosID)
        multimedio = multimedio_evento.mmID
        formulario = self.form_class(instance=multimedio)
        return render(request, self.template_name, {'formulario': formulario, 'imagEventosID': imagEventosID})

    def post(self, request, imagEventosID):
        multimedio_evento = MultimedioEvento.objects.get(imagEventosID=imagEventosID)
        multimedio = multimedio_evento.mmID
        formulario = self.form_class(request.POST or None, request.FILES or None, instance=multimedio)

        if formulario.is_valid():
            # Actualizar Multimedio
            formulario.save()

            # Actualizar MultimedioEvento dependiendo de mmStatus
            if multimedio.mmStatus == 1:
                multimedio_evento.estatus = 1
            elif multimedio.mmStatus==2:
                multimedio_evento.estatus=2


            multimedio_evento.save()

            return redirect('MultimediosEvento')

        return render(request, self.template_name, {'formulario': formulario, 'imagEventosID': imagEventosID})


#@permission_classes([AllowAny])
class vistaActEvento(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def get(self, request):
        actualizaciones = Actualizaciones.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(actualizaciones, 5)
            actualizaciones = paginator.page(page)
        except:
            raise Http404

        busqueda = request.GET.get("Buscar")
        if busqueda:
            actualizaciones = Usuarios.objects.filter(
                Q(id__icontains = busqueda) |
                Q(nombre__icontains = busqueda)
            ).distinct()
        return render(request, 'actualizaciones/actEvento.html', {'entity': actualizaciones,'paginator': paginator})

#@permission_classes([AllowAny])
class vistaActMultimedioEvento(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def get(self, request):
        actualizaciones = ActMultimedioEvento.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(actualizaciones, 5)
            actualizaciones = paginator.page(page)
        except:
            raise Http404

        busqueda = request.GET.get("Buscar")
        if busqueda:
            actualizaciones = Usuarios.objects.filter(
                Q(id__icontains = busqueda) |
                Q(nombre__icontains = busqueda)
            ).distinct()
        return render(request, 'actualizaciones/actMultimedioEvento.html', {'entity': actualizaciones,'paginator': paginator})

#@permission_classes([AllowAny])
class vistaActUbicacion(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def get(self, request):
        actualizaciones = actualizarUbicacion.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(actualizaciones, 5)
            actualizaciones = paginator.page(page)
        except:
            raise Http404

        busqueda = request.GET.get("Buscar")
        if busqueda:
            actualizaciones = Usuarios.objects.filter(
                Q(id__icontains = busqueda) |
                Q(nombre__icontains = busqueda)
            ).distinct()
        return render(request, 'actualizaciones/actUbicacion.html', {'entity': actualizaciones,'paginator': paginator})

#@permission_classes([AllowAny])
class vistaActMultimedioUbicacion(APIView):
    #authentication_classes = [TokenAuthentication]
    #permission_classes = [IsAuthenticated]
    #@api_view(['GET'])
    #@authentication_classes([JWTAuthentication])
    #@permission_classes([IsAuthenticated])
    def get(self, request):
        actualizaciones = ActMultimedioUbicacion.objects.all()
        page = request.GET.get('page', 1)

        try:
            paginator = Paginator(actualizaciones, 5)
            actualizaciones = paginator.page(page)
        except:
            raise Http404

        busqueda = request.GET.get("Buscar")
        if busqueda:
            actualizaciones = Usuarios.objects.filter(
                Q(id__icontains = busqueda) |
                Q(nombre__icontains = busqueda)
            ).distinct()
        return render(request, 'actualizaciones/actMultimedioUbicacion.html', {'entity': actualizaciones,'paginator': paginator})

#@permission_classes([AllowAny])
class vistaEventos(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, eventoID):
        try:
            evento = Evento.objects.get(eventoID=eventoID)
            multimedio = MultimedioEvento.objects.filter(eventoID=eventoID)
            calendario = Calendario.objects.filter(eventoID=eventoID)
            ubicacion = evento.ubicID
            actualizacionesUbicacion = actualizarUbicacion.objects.filter(ubicID=ubicacion.ubicID).first()
            actualizacion = Actualizaciones.objects.filter(eventoID=eventoID,estatus=1).first()
        except Evento.DoesNotExist:
            raise Http404

        return render(request, 'eventos/vistaEvento.html', {
            'evento': evento,
            'multimedio': multimedio,
            'calendario': calendario,
            'ubicacion': ubicacion,
            'actualizacionesUbicacion': actualizacionesUbicacion,
            'actualizacion': actualizacion
        })

#@permission_classes([AllowAny])
class VistaPunto(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, id):
        try:
            puntoTuristico = PuntoTuristico.objects.get(id=id)
            multimedio = MultimedioPuntoTuristico.objects.filter(puntoID=id,mmStatus=1)
        except PuntoTuristico.DoesNotExist:
            raise Http404

        return render(request, 'puntoTuristico/vistaPunto.html', {
            'puntoTuristico': puntoTuristico,
            'multimedios': multimedio,
        })
        
#def filtroPuntoTuristico(self,request,dato):
	#lista_puntos = []
	#puntos = Puntos.object.filter(numero=dato)
	#for puntos in self.get_queryset():
	#dato_punto = {}
	#dato_punto['nombre'] = puntos.nombre
	#dato_punto['tipopunto'] = puntos.tipopunto
	#lista_puntos.append(data_punto)
 #return HttpResponse(json.dumps(lista_puntos),content_type="application/json")
