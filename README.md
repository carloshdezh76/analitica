# Dashboard de ventas con Streamlit

Aplicación de análisis exploratorio de datos (EDA) con datos sintéticos de ventas.

## Contenido
- `app.py`: aplicación Streamlit.
- `requirements.txt`: dependencias de Python.

## Datos generados
La aplicación genera 1.000 registros y exactamente 10 columnas:
1. fecha
2. pedido_id
3. region
4. ciudad
5. categoria
6. producto
7. unidades
8. precio_unitario
9. descuento
10. ventas

Los datos son ficticios y se generan al ejecutar la aplicación. El botón de la barra lateral permite generar otra muestra aleatoria.

## Ejecutar localmente

Recomendado: Python 3.10 o superior.

```bash
pip install -r requirements.txt
streamlit run app.py
```

La aplicación se abrirá normalmente en `http://localhost:8501`.

## Publicar desde GitHub con Streamlit Community Cloud

1. Crea un repositorio en GitHub.
2. Sube `app.py` y `requirements.txt` a la raíz del repositorio.
3. Ingresa a Streamlit Community Cloud e inicia sesión con GitHub.
4. Selecciona **Create app** y el repositorio, la rama y el archivo principal `app.py`.
5. Pulsa **Deploy**.

No se requieren claves API ni archivos de datos externos.
