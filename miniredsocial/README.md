# MiniRedSocial

## Estructura

```
miniredsocial/
├── config/
│   ├── settings.py        
│   ├── urls.py            # rutas modulos
│   ├── asgi.py
│   └── wsgi.py
├── social/
│   ├── models.py          
│   ├── views_cuentas.py       # modulo 1
│   ├── views_publicaciones.py # modulo 2
│   ├── views_interacciones.py # modulo 3
│   ├── tests_cuentas.py
│   ├── tests_publicaciones.py
│   ├── tests_interacciones.py
│   ├── admin.py
│   └── migrations/0001_initial.py
├── templates/
│   ├── base.html
│   ├── cuentas/
│   ├── publicaciones/
│   └── interacciones/
├── static/
│   ├── css/estilos.css
│   ├── js/likes.js
│   └── images/avatar-default.png
├── manage.py
├── requirements.txt
├── miniredsocial/
│   └── .env.example
├── Procfile
└── build.sh
```

## Ejecutar en local

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ir a la carpeta del proyecto Django
cd miniredsocial

# 3. Base de datos PostgreSQL
python manage.py check
python manage.py migrate

# 4. Crear un superusuario para /admin/
python manage.py createsuperuser

# 5. Correr el servidor
python manage.py runserver
```

Abre <http://127.0.0.1:8000/>.

### Pruebas

```bash
python manage.py test social.tests_cuentas
python manage.py test social.tests_publicaciones
python manage.py test social.tests_interacciones
# o todas:
python manage.py test social
```

### Configurar PostgreSQL en local

Dentro de la carpeta `miniredsocial`, copia `.env.example` como `.env` y
define la conexión a tu servidor PostgreSQL:

```bash
Copy-Item .env.example .env
```

Ejemplo de `DATABASE_URL`:

```env
DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/miniredsocial
DJANGO_SECRET_KEY=cambia-esta-clave
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

## Despliegue (Render / Railway / Fly.io)

1. Sube el repo a GitHub (incluye `requirements.txt`, `Procfile` y `build.sh`).
2. Crea una base de datos PostgreSQL en el proveedor.
3. Configura las variables de entorno:
   - `DJANGO_SECRET_KEY` (larga y aleatoria)
   - `DJANGO_DEBUG=False`
   - `DJANGO_ALLOWED_HOSTS=tu-dominio.onrender.com`
   - `DATABASE_URL=postgres://...` (la da el proveedor)
4. Comando de build: `bash build.sh`
5. Comando de inicio: `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`


## Notas importantes

- `Perfil/editar/` va antes que `perfil/<str:username>/` en `config/urls.py` para que Django no interprete "editar" como username.
- Los likes se envían con `fetch` y requieren la cookie CSRF; el JS la toma del atributo `data-csrf` o de la cookie `csrftoken`.
- Las imágenes subidas van a `media/`; ese directorio no se versiona (está en `.gitignore`). En producción configura almacenamiento persistente si el proveedor no lo ofrece.
