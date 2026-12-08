# docker-compose-taskmanager — Gestion des taches

Application web multi-conteneurs de **gestion des taches** orchestree avec **Docker Compose** :
un frontend Nginx (page HTML/CSS/JS), un backend API REST Flask (Python) et une base MySQL 8.0,
tous relies par le reseau Compose automatique.

## Architecture

```
+---------------------+        +----------------------+        +------------------+
|     frontend        |  /api/ |       backend        |  3306  |        db        |
|  Nginx (port 80)    | -----> |  Flask (port 5000)   | -----> |  MySQL 8.0       |
|  http://localhost:  | proxy  |  API REST /api/tasks |        |  tasksdb         |
|       8080          |        |                      |        |  volume:         |
|  fichiers statiques |        |  mysql-connector-    |        |  mysql-data      |
|  + reverse proxy    |        |  python              |        |  /var/lib/mysql  |
+---------------------+        +----------------------+        +------------------+
        |                                                             |
        +---------------- reseau Docker Compose automatique ----------+
```

Les trois services communiquent sur le reseau Compose par defaut, par nom de service
(`backend`, `db`). Le frontend publie le port **8080:80** ; le backend ne publie aucun port
(il n'est accessible que via le proxy Nginx) ; MySQL n'est accessible que sur le reseau interne.

## Prerequis

- Docker Engine + Docker Compose v2 (`docker compose version`)
- Un navigateur web

## Demarrage

```bash
docker compose up -d --build
docker compose ps
```

Puis ouvrir : **http://localhost:8080**

## API REST

| Methode | Endpoint              | Description                     |
|---------|-----------------------|---------------------------------|
| GET     | /api/health           | Etat de l'API et de la base     |
| GET     | /api/tasks            | Liste toutes les taches         |
| GET     | /api/tasks/\<id\>     | Detail d'une tache              |
| POST    | /api/tasks            | Cree une tache (JSON: title, description) |
| PUT     | /api/tasks/\<id\>     | Modifie une tache (title, description, done) |
| DELETE  | /api/tasks/\<id\>     | Supprime une tache              |

Exemple :

```bash
curl http://localhost:8080/api/tasks
curl -X POST http://localhost:8080/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Ma tache", "description": "Test"}'
```

## Commandes de test utiles

```bash
docker compose ps                         # etat des services
docker compose logs -f backend            # logs du backend
docker compose exec db mysql -uappuser -papppass tasksdb -e "SELECT * FROM tasks;"
docker network ls                         # reseaux Docker
docker network inspect docker-compose-taskmanager_default   # reseau du projet
docker volume ls                          # volumes Docker
```

## Test de persistance des donnees

Les donnees MySQL sont stockees dans le volume nomme **`mysql-data`** (monte sur
`/var/lib/mysql` dans le conteneur `db`). Le script `database/init.sql` n'est execute
qu'au **premier** demarrage du volume.

```bash
# 1. Creer une tache, puis armer sans supprimer le volume : les donnees RESTENT
docker compose down
docker compose up -d
# -> la tache creee est toujours presente

# 2. Supprimer TOUTES les donnees : docker compose down -v supprime aussi le volume
#    nomme mysql-data (ou MySQL stocke /var/lib/mysql), donc la base est reinitialisee
docker compose down -v
docker compose up -d
# -> retour aux 3 taches d'exemple de init.sql
```

## Captures d'ecran

Voir `screenshots/README.md` pour la liste des captures a realiser.

## Structure du projet

```
docker-compose-taskmanager/
├── compose.yaml          # Orchestration des 3 services
├── frontend/             # Nginx + HTML/CSS/JS (port 8080)
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   ├── nginx.conf
│   └── Dockerfile
├── backend/              # API REST Flask (interne : 5000)
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── database/
│   └── init.sql          # Creation de la table tasks + donnees d'exemple
├── screenshots/          # Captures d'ecran du TP
├── README.md
└── .gitignore
```
