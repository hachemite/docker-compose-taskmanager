# Image Nginx legere
FROM nginx:alpine

# Configuration Nginx (proxy /api/ -> backend:5000)
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Fichiers statiques de l'application
COPY index.html style.css app.js /usr/share/nginx/html/

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
