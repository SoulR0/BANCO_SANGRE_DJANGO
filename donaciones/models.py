from django.db import models


class TblMaestra(models.Model):
    maes_id = models.AutoField(primary_key=True)
    maes_nombre = models.CharField(max_length=100)
    maes_valor = models.CharField(max_length=50, blank=True, null=True)
    padre_id = models.IntegerField(blank=True, null=True)
    dependencia_id = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'tbl_maestra'


class TblDonante(models.Model):
    id_donante = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=200)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    sexo = models.CharField(max_length=1, blank=True, null=True)
    tipo_sangre_id = models.IntegerField()
    ciudad_id = models.IntegerField(blank=True, null=True)
    telefono = models.CharField(max_length=30, blank=True, null=True)
    fecha_ultima_donacion = models.DateField(blank=True, null=True)
    activo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'tbl_donante'


class TblHospital(models.Model):
    id_hospital = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=200)
    direccion = models.CharField(max_length=300, blank=True, null=True)
    ciudad_id = models.IntegerField(blank=True, null=True)
    telefono = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'tbl_hospital'


class TblDonacion(models.Model):
    id_donacion = models.AutoField(primary_key=True)
    id_donante = models.ForeignKey(TblDonante, models.DO_NOTHING, db_column='id_donante')
    tipo_sangre_id = models.IntegerField()
    fecha_donacion = models.DateField()
    volumen_ml = models.IntegerField(blank=True, null=True)
    estado_id = models.IntegerField(blank=True, null=True)
    codigo_unidad = models.CharField(unique=True, max_length=50, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'tbl_donacion'


class TblSolicitud(models.Model):
    id_solicitud = models.AutoField(primary_key=True)
    id_hospital = models.ForeignKey(TblHospital, models.DO_NOTHING, db_column='id_hospital')
    tipo_sangre_id = models.IntegerField()
    unidades_requeridas = models.IntegerField(blank=True, null=True)
    fecha_solicitud = models.DateField()
    estado_id = models.IntegerField(blank=True, null=True)
    observaciones = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'tbl_solicitud'


class TblDetalleSolicitud(models.Model):
    id_detalle = models.AutoField(primary_key=True)
    id_solicitud = models.ForeignKey(TblSolicitud, models.DO_NOTHING, db_column='id_solicitud')
    id_donacion = models.ForeignKey(TblDonacion, models.DO_NOTHING, db_column='id_donacion')
    unidades_enviadas = models.IntegerField(blank=True, null=True)
    volumen_ml = models.IntegerField(blank=True, null=True)
    fecha_envio = models.DateField()
    observaciones = models.CharField(max_length=300, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'tbl_detalle_solicitud'
        unique_together = (('id_solicitud', 'id_donacion'),)


class VwInventarioSangre(models.Model):
    tipo_sangre_id = models.IntegerField(primary_key=True)
    bolsas_registradas = models.BigIntegerField(blank=True, null=True)
    volumen_total_ml = models.DecimalField(max_digits=32, decimal_places=0, blank=True, null=True)
    bolsas_disponibles = models.BigIntegerField(blank=True, null=True)
    volumen_disponible_ml = models.DecimalField(max_digits=32, decimal_places=0, blank=True, null=True)
    bolsas_usadas = models.BigIntegerField(blank=True, null=True)
    bolsas_vencidas = models.BigIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vw_inventario_sangre'


class VwReporteDonacionesMensual(models.Model):
    periodo = models.CharField(primary_key=True, max_length=7)
    total_donaciones = models.BigIntegerField(blank=True, null=True)
    volumen_total_ml = models.DecimalField(max_digits=32, decimal_places=0, blank=True, null=True)
    volumen_promedio_ml = models.DecimalField(max_digits=23, decimal_places=2, blank=True, null=True)
    donantes_activos = models.BigIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vw_reporte_donaciones_mensual'