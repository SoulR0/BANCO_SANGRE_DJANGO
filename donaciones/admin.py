from django.contrib import admin
from django.utils.html import format_html
from .models import (
    TblMaestra, TblDonante, TblHospital, TblDonacion, 
    TblSolicitud, TblDetalleSolicitud,
    VwInventarioSangre, VwReporteDonacionesMensual
)

# ===========================================
# TABLA MAESTRA
# ===========================================

@admin.register(TblMaestra)
class MaestraAdmin(admin.ModelAdmin):
    list_display = ['maes_id', 'maes_nombre', 'maes_valor', 'padre_id', 'dependencia_id']
    list_filter = ['padre_id']
    search_fields = ['maes_nombre', 'maes_valor']
    ordering = ['maes_id']

# ===========================================
# DONANTES
# ===========================================

@admin.register(TblDonante)
class DonanteAdmin(admin.ModelAdmin):
    list_display = ['id_donante', 'nombre', 'tipo_sangre_display', 'sexo', 
                    'fecha_ultima_donacion', 'puede_donar_badge', 'activo_badge']
    list_filter = ['activo', 'sexo', 'tipo_sangre_id', 'ciudad_id']
    search_fields = ['nombre', 'telefono']
    readonly_fields = ['puede_donar_info']
    ordering = ['-id_donante']
    
    fieldsets = (
        ('Información Personal', {
            'fields': ('nombre', 'fecha_nacimiento', 'sexo', 'telefono')
        }),
        ('Información Médica', {
            'fields': ('tipo_sangre_id', 'fecha_ultima_donacion', 'puede_donar_info')
        }),
        ('Ubicación y Estado', {
            'fields': ('ciudad_id', 'activo')
        }),
    )
    
    def tipo_sangre_display(self, obj):
        # Aquí deberías mapear el ID al nombre del tipo de sangre
        # Depende de cómo tengas configurada tu tabla maestra
        tipos = {1: 'A-', 2: 'A+', 3: 'B-', 4: 'B+', 5: 'O-', 6: 'O+', 7: 'AB-', 8: 'AB+'}
        return tipos.get(obj.tipo_sangre_id, f'ID:{obj.tipo_sangre_id}')
    tipo_sangre_display.short_description = 'Tipo de Sangre'
    
    def puede_donar_badge(self, obj):
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT fn_puede_donar(%s)", [obj.id_donante])
            puede = cursor.fetchone()[0]
        
        if puede:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 5px 10px; border-radius: 5px;">✓ Puede donar</span>'
            )
        else:
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 5px 10px; border-radius: 5px;">✗ No puede donar aún</span>'
            )
    puede_donar_badge.short_description = 'Estado Donación'
    
    def activo_badge(self, obj):
        if obj.activo:
            return format_html(
                '<span style="color: green;">● Activo</span>'
            )
        return format_html(
            '<span style="color: red;">● Inactivo</span>'
        )
    activo_badge.short_description = 'Estado'
    
    def puede_donar_info(self, obj):
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT fn_puede_donar(%s)", [obj.id_donante])
            puede = cursor.fetchone()[0]
        
        if puede:
            return "✓ Este donante PUEDE donar sangre (han pasado más de 60 días)"
        else:
            if obj.fecha_ultima_donacion:
                from datetime import date
                dias = (date.today() - obj.fecha_ultima_donacion).days
                faltan = 60 - dias
                return f"✗ Debe esperar {faltan} días más para poder donar"
            return "Sin donaciones previas"
    puede_donar_info.short_description = 'Verificación de Donación'

# ===========================================
# HOSPITALES
# ===========================================

@admin.register(TblHospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ['id_hospital', 'nombre', 'direccion', 'telefono', 'ciudad_id']
    search_fields = ['nombre', 'direccion', 'telefono']
    list_filter = ['ciudad_id']
    ordering = ['nombre']

# ===========================================
# DONACIONES
# ===========================================

@admin.register(TblDonacion)
class DonacionAdmin(admin.ModelAdmin):
    list_display = ['id_donacion', 'codigo_unidad', 'donante_nombre', 
                    'tipo_sangre_display', 'fecha_donacion', 'volumen_badge', 'estado_id']
    list_filter = ['fecha_donacion', 'estado_id', 'tipo_sangre_id']
    search_fields = ['codigo_unidad', 'id_donante__nombre']
    readonly_fields = ['donante_info', 'volumen_original']
    date_hierarchy = 'fecha_donacion'
    ordering = ['-fecha_donacion']
    
    fieldsets = (
        ('Información de la Donación', {
            'fields': ('codigo_unidad', 'id_donante', 'donante_info', 'fecha_donacion')
        }),
        ('Detalles Médicos', {
            'fields': ('tipo_sangre_id', 'volumen_ml', 'volumen_original', 'estado_id')
        }),
    )
    
    def donante_nombre(self, obj):
        return obj.id_donante.nombre if obj.id_donante else 'Sin donante'
    donante_nombre.short_description = 'Donante'
    donante_nombre.admin_order_field = 'id_donante__nombre'
    
    def tipo_sangre_display(self, obj):
        tipos = {1: 'A-', 2: 'A+', 3: 'B-', 4: 'B+', 5: 'O-', 6: 'O+', 7: 'AB-', 8: 'AB+'}
        return tipos.get(obj.tipo_sangre_id, f'ID:{obj.tipo_sangre_id}')
    tipo_sangre_display.short_description = 'Tipo de Sangre'
    
    def volumen_badge(self, obj):
        if obj.volumen_ml <= 0:
            color = '#dc3545'  # Rojo
            texto = f'{obj.volumen_ml} ml (AGOTADA)'
        elif obj.volumen_ml < 200:
            color = '#ffc107'  # Amarillo
            texto = f'{obj.volumen_ml} ml (BAJA)'
        else:
            color = '#28a745'  # Verde
            texto = f'{obj.volumen_ml} ml'
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 5px; font-weight: bold;">{}</span>',
            color, texto
        )
    volumen_badge.short_description = 'Volumen Disponible'
    
    def donante_info(self, obj):
        if obj.id_donante:
            return f"{obj.id_donante.nombre} - {obj.id_donante.telefono}"
        return "Sin información"
    donante_info.short_description = 'Info del Donante'
    
    def volumen_original(self, obj):
        return "450-500 ml aprox. (volumen inicial estándar)"
    volumen_original.short_description = 'Volumen Original'

# ===========================================
# SOLICITUDES
# ===========================================

@admin.register(TblSolicitud)
class SolicitudAdmin(admin.ModelAdmin):
    list_display = ['id_solicitud', 'hospital_nombre', 'tipo_sangre_display', 
                    'unidades_requeridas', 'fecha_solicitud', 'estado_badge']
    list_filter = ['fecha_solicitud', 'estado_id', 'tipo_sangre_id']
    search_fields = ['id_hospital__nombre', 'observaciones']
    readonly_fields = ['hospital_info']
    date_hierarchy = 'fecha_solicitud'
    ordering = ['-fecha_solicitud']
    
    fieldsets = (
        ('Información de la Solicitud', {
            'fields': ('id_hospital', 'hospital_info', 'fecha_solicitud')
        }),
        ('Requerimientos', {
            'fields': ('tipo_sangre_id', 'unidades_requeridas', 'estado_id')
        }),
        ('Observaciones', {
            'fields': ('observaciones',)
        }),
    )
    
    def hospital_nombre(self, obj):
        return obj.id_hospital.nombre if obj.id_hospital else 'Sin hospital'
    hospital_nombre.short_description = 'Hospital'
    hospital_nombre.admin_order_field = 'id_hospital__nombre'
    
    def tipo_sangre_display(self, obj):
        tipos = {1: 'A-', 2: 'A+', 3: 'B-', 4: 'B+', 5: 'O-', 6: 'O+', 7: 'AB-', 8: 'AB+'}
        return tipos.get(obj.tipo_sangre_id, f'ID:{obj.tipo_sangre_id}')
    tipo_sangre_display.short_description = 'Tipo de Sangre'
    
    def estado_badge(self, obj):
        estados = {
            None: ('#6c757d', 'Sin estado'),
            1: ('#17a2b8', 'Pendiente'),
            2: ('#ffc107', 'En proceso'),
            3: ('#28a745', 'Completada'),
            4: ('#dc3545', 'Cancelada')
        }
        color, texto = estados.get(obj.estado_id, ('#6c757d', 'Desconocido'))
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 5px;">{}</span>',
            color, texto
        )
    estado_badge.short_description = 'Estado'
    
    def hospital_info(self, obj):
        if obj.id_hospital:
            return f"{obj.id_hospital.nombre} - {obj.id_hospital.direccion}"
        return "Sin información"
    hospital_info.short_description = 'Info del Hospital'

# ===========================================
# DETALLE SOLICITUDES
# ===========================================

@admin.register(TblDetalleSolicitud)
class DetalleSolicitudAdmin(admin.ModelAdmin):
    list_display = ['id_detalle', 'solicitud_id', 'donacion_codigo', 
                    'unidades_enviadas', 'volumen_ml', 'fecha_envio']
    list_filter = ['fecha_envio']
    search_fields = ['id_solicitud__id_solicitud', 'id_donacion__codigo_unidad']
    readonly_fields = ['info_solicitud', 'info_donacion']
    date_hierarchy = 'fecha_envio'
    ordering = ['-fecha_envio']
    
    fieldsets = (
        ('Relaciones', {
            'fields': ('id_solicitud', 'info_solicitud', 'id_donacion', 'info_donacion')
        }),
        ('Detalles del Envío', {
            'fields': ('unidades_enviadas', 'volumen_ml', 'fecha_envio')
        }),
        ('Observaciones', {
            'fields': ('observaciones',)
        }),
    )
    
    def solicitud_id(self, obj):
        return f"SOL-{obj.id_solicitud.id_solicitud}"
    solicitud_id.short_description = 'Solicitud'
    
    def donacion_codigo(self, obj):
        return obj.id_donacion.codigo_unidad if obj.id_donacion else 'Sin código'
    donacion_codigo.short_description = 'Código Donación'
    
    def info_solicitud(self, obj):
        if obj.id_solicitud:
            return f"Hospital: {obj.id_solicitud.id_hospital.nombre} - Fecha: {obj.id_solicitud.fecha_solicitud}"
        return "Sin información"
    info_solicitud.short_description = 'Información de Solicitud'
    
    def info_donacion(self, obj):
        if obj.id_donacion:
            return f"Código: {obj.id_donacion.codigo_unidad} - Donante: {obj.id_donacion.id_donante.nombre}"
        return "Sin información"
    info_donacion.short_description = 'Información de Donación'

# ===========================================
# VISTAS (SOLO LECTURA)
# ===========================================

@admin.register(VwInventarioSangre)
class InventarioSangreAdmin(admin.ModelAdmin):
    list_display = ['tipo_sangre_id', 'bolsas_registradas', 'volumen_total_ml', 
                    'bolsas_disponibles', 'volumen_disponible_ml', 
                    'bolsas_usadas', 'bolsas_vencidas']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(VwReporteDonacionesMensual)
class ReporteDonacionesMensualAdmin(admin.ModelAdmin):
    list_display = ['periodo', 'total_donaciones', 'volumen_total_ml', 
                    'volumen_promedio_ml', 'donantes_activos']
    ordering = ['-periodo']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False

# Personalización del sitio admin
admin.site.site_header = "Banco de Sangre - Administración"
admin.site.site_title = "Banco de Sangre Admin"
admin.site.index_title = "Panel de Control"