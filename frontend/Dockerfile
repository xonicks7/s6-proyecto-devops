# Imagen del frontend: servidor web Nginx (alpine = imagen liviana)
FROM nginx:alpine

# Archivos estáticos de la interfaz (HTML, CSS, JS)
COPY src/ /usr/share/nginx/html/

# Puerto interno del contenedor; Compose lo publica como 8080:80
EXPOSE 80

# Healthcheck: el contenedor se comprueba a sí mismo (127.0.0.1 = el propio contenedor)
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -q --spider http://127.0.0.1/ || exit 1
