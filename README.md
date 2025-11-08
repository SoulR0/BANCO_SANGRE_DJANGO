# 🩸 Sistema de Banco de Sangre

Sistema web desarrollado con Django para la gestión de donaciones de sangre, inventario y solicitudes hospitalarias.

## Características

- Gestión de donantes y donaciones
- Control de inventario de sangre por tipo
- Administración de hospitales y solicitudes
- Verificación automática de elegibilidad para donar (función MySQL)
- Panel de administración completo
- Reportes y estadísticas

## Tecnologías

- Python 3.12
- Django 5.2.8
- MySQL 8.0
- HTML/CSS

## Instalación

### Requisitos previos
- Python 3.12+
- MySQL Server
- Git

### Pasos de instalación

1. Clonar el repositorio:
```bash
git clone https://github.com/TU_USUARIO/banco-sangre.git
cd banco-sangre
```

2. Crear entorno virtual:
```bash
python -m venv venv
venv\Scripts\activate  # En Windows
# source venv/bin/activate  # En Linux/Mac
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Configurar base de datos:
- Crear la base de datos en MySQL ejecutando el script SQL proporcionado
- Editar `banco_sangre/settings.py` con tus credenciales de MySQL:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'banco_sangre_maestra_5_6',
        'USER': 'tu_usuario',
        'PASSWORD': 'tu_contraseña',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

5. Aplicar migraciones:
```bash
python manage.py migrate --fake-initial
```

6. Crear superusuario:
```bash
python manage.py createsuperuser
```

7. Ejecutar servidor:
```bash
python manage.py runserver
```

##  Uso

- **Página principal**: http://127.0.0.1:8000/
- **Panel de administración**: http://127.0.0.1:8000/admin/

##  Estructura del proyecto
```
Proyecto_S/
├── banco_sangre/          # Configuración principal
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── donaciones/            # Aplicación principal
│   ├── models.py          # Modelos ORM
│   ├── views.py           # Vistas
│   ├── admin.py           # Configuración admin
│   ├── urls.py            # URLs
│   └── templates/         # Plantillas HTML
├── manage.py
├── requirements.txt
└── README.md
```

## Funcionalidades destacadas

### Funciones MySQL implementadas
- `fn_puede_donar()`: Verifica si un donante puede donar (60 días desde última donación)
- `fn_es_compatible()`: Verifica compatibilidad de tipos de sangre

### Vistas MySQL
- `vw_inventario_sangre`: Inventario en tiempo real
- `vw_reporte_donaciones_mensual`: Reportes mensuales

### Triggers
- Validación automática de donaciones
- Control de volumen disponible
- Actualización de estados

## 📝 Licencia

Este proyecto fue desarrollado para fines académicos.

## ✨ Autor

Luis Miguel Barros - Universidad de La Guajira