from django.shortcuts import render, get_object_or_404
from django.db import connection
from .models import TblDonante, TblDonacion, TblHospital, TblSolicitud

def inicio(request):
    """Página principal del banco de sangre"""
    # Estadísticas generales
    total_donantes = TblDonante.objects.filter(activo=1).count()
    total_donaciones = TblDonacion.objects.count()
    total_hospitales = TblHospital.objects.count()
    
    context = {
        'total_donantes': total_donantes,
        'total_donaciones': total_donaciones,
        'total_hospitales': total_hospitales,
    }
    return render(request, 'inicio.html', context)

def lista_donantes(request):
    """Lista todos los donantes activos"""
    donantes = TblDonante.objects.filter(activo=1).order_by('-id_donante')
    
    # Agregar información de si pueden donar
    donantes_con_estado = []
    for donante in donantes:
        with connection.cursor() as cursor:
            cursor.execute("SELECT fn_puede_donar(%s)", [donante.id_donante])
            puede_donar = cursor.fetchone()[0]
        
        donantes_con_estado.append({
            'donante': donante,
            'puede_donar': puede_donar
        })
    
    return render(request, 'donantes.html', {'donantes': donantes_con_estado})

def detalle_donante(request, id):
    """Muestra el detalle de un donante específico"""
    donante = get_object_or_404(TblDonante, id_donante=id)
    donaciones = TblDonacion.objects.filter(id_donante=donante).order_by('-fecha_donacion')
    
    # Verificar si puede donar
    with connection.cursor() as cursor:
        cursor.execute("SELECT fn_puede_donar(%s)", [id])
        puede_donar = cursor.fetchone()[0]
    
    context = {
        'donante': donante,
        'donaciones': donaciones,
        'puede_donar': puede_donar
    }
    return render(request, 'detalle_donante.html', context)

def inventario(request):
    """Muestra el inventario de sangre disponible"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM vw_inventario_sangre")
        columns = [col[0] for col in cursor.description]
        inventario = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    # Mapear tipos de sangre
    tipos_sangre = {1: 'A-', 2: 'A+', 3: 'B-', 4: 'B+', 5: 'O-', 6: 'O+', 7: 'AB-', 8: 'AB+'}
    for item in inventario:
        item['tipo_sangre_nombre'] = tipos_sangre.get(item['tipo_sangre_id'], 'Desconocido')
    
    return render(request, 'inventario.html', {'inventario': inventario})

def hospitales(request):
    """Lista todos los hospitales"""
    lista_hospitales = TblHospital.objects.all().order_by('nombre')
    return render(request, 'hospitales.html', {'hospitales': lista_hospitales})

def solicitudes(request):
    """Lista todas las solicitudes de sangre"""
    lista_solicitudes = TblSolicitud.objects.select_related('id_hospital').order_by('-fecha_solicitud')
    
    # Mapear tipos de sangre y estados
    tipos_sangre = {1: 'A-', 2: 'A+', 3: 'B-', 4: 'B+', 5: 'O-', 6: 'O+', 7: 'AB-', 8: 'AB+'}
    estados = {1: 'Pendiente', 2: 'En proceso', 3: 'Completada', 4: 'Cancelada'}
    
    solicitudes_data = []
    for solicitud in lista_solicitudes:
        solicitudes_data.append({
            'solicitud': solicitud,
            'tipo_sangre_nombre': tipos_sangre.get(solicitud.tipo_sangre_id, 'Desconocido'),
            'estado_nombre': estados.get(solicitud.estado_id, 'Sin estado')
        })
    
    return render(request, 'solicitudes.html', {'solicitudes': solicitudes_data})