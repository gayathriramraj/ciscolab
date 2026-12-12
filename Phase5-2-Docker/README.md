# Inventory Docker Lab — participant guide

Ubuntu XFCE / Linux Docker Engine. One project, progressively deployed. Run commands on the Ubuntu host, not inside a DinD worker. No extra VMs or Swarm are needed. Internet access to Docker Hub and PyPI is needed for the first build. All data is synthetic. The application uses a development server and a training secret; do not expose it to the public internet. Use Firefox inside Ubuntu. Ports 18000, 18001 and 18080 must be free. Resource names below are dedicated to this exercise; check for existing resources before removing anything.

## 1 — Prepare and understand the project

Extract the archive and change into the `inventory-docker-lab` directory. Open it in an editor if available. `manage.py` runs Django commands; `config/settings.py` configures SQLite; `config/urls.py` maps URLs; `inventory/models.py` defines Product; `forms.py` validates input; `views.py` reads and writes records; `templates/inventory/index.html` renders the UI; `migrations/0001_initial.py` defines the initial database schema. `Dockerfile` packages the application, `nginx/default.conf` configures the proxy, `compose.yaml` defines the multi-container deployment. No host Python or Django installation is required.

```sh
sudo docker version
sudo docker compose version
ls -la
```
Compose v2 is required only for phase 9 onward. If unavailable, use the manual phases and ask the lab administrator to enable the Compose plugin. The `sudo` commands assume your lab grants Docker access.

## 2 — Build the image

```sh
sudo docker pull python:3.12-slim
sudo docker build -t inventory-django:1.0 .
sudo docker image ls inventory-django
sudo docker image history inventory-django:1.0
sudo docker run --rm inventory-django:1.0 python manage.py test
```
The dot is the build context. FROM selects the Python image from Docker Hub; WORKDIR sets /app; COPY requirements.txt and RUN pip install install Django at build time; COPY . . adds source; RUN mkdir creates /data; EXPOSE documents port 8000; CMD runs migrations then the training web server at runtime. `0.0.0.0` lets Django accept traffic on its container network interface. `.dockerignore` excludes the database, credentials and other unnecessary files. Build again with the same command to observe cache reuse. Python/Django are packaged in the image, not installed into Ubuntu by the build. The test command overrides CMD and uses an isolated Django test database.

## 3 — Run and access a container (no named volume yet)

```sh
sudo docker run -d --name inventory-demo-a -p 127.0.0.1:18000:8000 inventory-django:1.0
sudo docker ps
sudo docker logs inventory-demo-a
curl http://127.0.0.1:18000/health/
```
Wait until the server is ready. Open http://localhost:18000 in Firefox inside Ubuntu. Add Laptop (20) and Monitor (0). The HTML form POST goes to Django, which validates and saves to SQLite, then redirects to the list. The status is calculated in the template. The hostname on the page identifies the container. Inspect the database:

```sh
sudo docker exec inventory-demo-a ls -l /data/db.sqlite3
sudo docker exec inventory-demo-a python manage.py shell -c 'from inventory.models import Product; print(list(Product.objects.values()))'
```
## 4 — Same image, separate containers, and lifecycle

```sh
sudo docker run -d --name inventory-demo-b -p 127.0.0.1:18001:8000 inventory-django:1.0
sudo docker ps
```
Open http://localhost:18001. It has a different hostname and an empty inventory. Both use the same image and internal port 8000 but different published host ports. Container A and B each have a separate writable layer.

```sh
sudo docker stop inventory-demo-a
sudo docker ps -a
sudo docker start inventory-demo-a
```
Refresh 18000: records still exist. Now delete only A and recreate it:

```sh
sudo docker stop inventory-demo-a
sudo docker rm inventory-demo-a
sudo docker run -d --name inventory-demo-a -p 127.0.0.1:18000:8000 inventory-django:1.0
```
Refresh after startup: records are gone, because the old writable layer was deleted. Migrations create a new empty database. Remove both disposable containers before continuing:

```sh
sudo docker stop inventory-demo-a inventory-demo-b
sudo docker rm inventory-demo-a inventory-demo-b
```
## 5 — Persistent SQLite with a named volume

```sh
sudo docker volume create inventory-data
sudo docker run -d --name inventory-app -p 127.0.0.1:18000:8000 -v inventory-data:/data inventory-django:1.0
```
Add Keyboard (15) and Mouse (30) at http://localhost:18000. The database file now lives in the named volume, mounted as /data.

```sh
sudo docker volume inspect inventory-data
sudo docker inspect inventory-app --format '{{json .Mounts}}'
sudo docker stop inventory-app
sudo docker rm inventory-app
sudo docker run -d --name inventory-app -p 127.0.0.1:18000:8000 -v inventory-data:/data inventory-django:1.0
```
Refresh after startup: Keyboard and Mouse remain. The volume survives container removal. Do not run multiple independent SQLite writers against this volume for this exercise.

## 6 — Bind mount: edit HTML on Ubuntu without rebuilding

Create a separate template copy and a disposable second container (no production/persistent database attached):

```sh
cp -r inventory/templates dev-templates
sudo docker run -d --name inventory-bind -p 127.0.0.1:18001:8000 --mount type=bind,source="$PWD/dev-templates",target=/app/inventory/templates,readonly inventory-django:1.0
```
Open http://localhost:18001. Edit the copied template on Ubuntu:

```sh
sed -i 's/Inventory Lab v1/Bind mount live update/' dev-templates/inventory/index.html
```
Refresh: the text changes without rebuilding or restarting (the lab uses uncached Django template loaders). Port 18000 remains unchanged. Docker mounts the existing host folder instead of copying it into an image. `readonly` prevents container writes, not host edits. Clean up the disposable container:

```sh
sudo docker stop inventory-bind
sudo docker rm inventory-bind
```
## 7 — Build a private bridge network and remove Django's published port

```sh
sudo docker stop inventory-app
sudo docker rm inventory-app
sudo docker network create inventory-net
sudo docker run -d --name inventory-app --network inventory-net --network-alias app -v inventory-data:/data inventory-django:1.0
sudo docker network inspect inventory-net
```
Django still listens on its internal port 8000. The old browser address localhost:18000 no longer works because no host port is published. Test Docker DNS and the internal connection (retry after startup):

```sh
sudo docker run --rm --network inventory-net busybox wget -qO- http://app:8000/health/
sudo docker run --rm --network bridge busybox wget -qO- http://app:8000/health/
```
The first returns JSON; the second should fail to resolve `app` on the default bridge. `localhost` inside a normally network-isolated container means that container itself. This tests name resolution, not absolute security isolation.

## 8 — Add NGINX as a reverse proxy

Read `nginx/default.conf`: proxy_pass sends requests to `app:8000`; the Host header is preserved so Django's host and CSRF checks work. Mount the file read-only into NGINX. Run from the project folder:

```sh
sudo docker run -d --name inventory-proxy --network inventory-net -p 127.0.0.1:18080:80 --mount type=bind,source="$PWD/nginx/default.conf",target=/etc/nginx/conf.d/default.conf,readonly nginx:alpine
sudo docker ps
curl http://127.0.0.1:18080/health/
```
Open http://localhost:18080 in Ubuntu Firefox. Verify previous products and add another (e.g. USB Cable, 7). Only NGINX publishes a host port. NGINX connects to Django using the alias `app`. SQLite is not a server/container; Django uses the file in the volume. Inspect traffic:

```sh
sudo docker logs inventory-proxy --tail 20
sudo docker logs inventory-app --tail 20
```
## 9 — Automate with Docker Compose

Remove manual containers and network before Compose takes over, but retain the volume:

```sh
sudo docker stop inventory-proxy inventory-app
sudo docker rm inventory-proxy inventory-app
sudo docker network rm inventory-net
sudo docker volume create inventory-data
sudo docker compose config
sudo docker compose up -d --build
sudo docker compose ps
sudo docker compose logs --tail 20
```
Open http://localhost:18080. The same inventory remains. Compose creates `inventorylab_default`, service `app` and `proxy`. The `external: true` volume refers to the existing inventory-data volume and is not owned by Compose. The health check waits for Django to answer before starting NGINX.

```sh
sudo docker compose exec proxy wget -qO- http://app:8000/health/
sudo docker compose down
sudo docker volume ls
sudo docker compose up -d
```
Verify the same records. `stop` retains project containers; `down` removes them and the project network, but retains images and this external volume. Even `down -v` does not delete this external volume, although it deletes Compose-owned named volumes in other projects. Do not use it casually.

## 10 — Build an upgraded version and demonstrate cache

Edit `inventory/templates/inventory/index.html` (the original, not the dev copy):

```sh
sed -i 's/Inventory Lab v1/Inventory Lab v2/' inventory/templates/inventory/index.html
sudo docker build -t inventory-django:2.0 .
sudo docker image ls inventory-django
```
The currently running Compose container still uses the old image. Refresh the browser to verify v1 is still shown. Apply the new version and recreate both containers so NGINX resolves the new Django IP:

```sh
sudo env IMAGE_TAG=2.0 docker compose up -d --no-build --force-recreate
sudo env IMAGE_TAG=2.0 docker compose ps
```
Refresh: v2 appears, inventory data remains. The version is selected through IMAGE_TAG in compose.yaml. Use the same environment value for later `up` commands to keep v2 (default is 1.0). Keep v1 for rollback. To roll back:

```sh
sudo docker compose up -d --no-build --force-recreate
```
This particular upgrade does not alter the database schema; real rollbacks need migration planning.

## 11 — Optional registry demonstration

Docker Hub account and an existing repository named inventory-django with push permission are required. Use only synthetic data and never push secrets. Replace the username with your own. (The database is excluded from the build context.)

```sh
HUB_USER=your_actual_username
sudo docker login -u "$HUB_USER"
sudo docker tag inventory-django:2.0 "$HUB_USER/inventory-django:2.0"
sudo docker push "$HUB_USER/inventory-django:2.0"
sudo docker logout
```
On a separate authorized Docker host, pull and run the image using the same published port syntax. It has application code and dependencies but none of the inventory-data records. If your environment cannot access a registry, demonstrate offline image transfer instead (not a registry): `sudo docker save -o inventory-image.tar inventory-django:2.0`; on a compatible target, `sudo docker load -i inventory-image.tar`.

## 12 — Troubleshoot and clean up

If a container exits, use `sudo docker ps -a` then `sudo docker logs NAME`. For Compose use `sudo docker compose logs app` or `proxy`. Port conflict: select an unused host port and adjust browser URL accordingly. NGINX 502: check Django logs, shared network and health endpoint; if you manually recreate Django, restart the proxy so it resolves the current IP. DisallowedHost/403: use localhost URL as documented and preserve the proxy Host header. Permission failures: ask the lab administrator; do not disable security controls. For Docker 27.x loopback publishing has a known same-L2 reachability caveat; keep the lab on a trusted isolated network. The Django dev server and root default container user are intentionally used for this exercise, not production. SQLite is appropriate for a small single-instance demo, not a shared multi-replica database.

```sh
sudo docker compose down
```
This preserves inventory-data. Only if you intentionally want to permanently erase the lab records:

```sh
sudo docker volume rm inventory-data
```
Remove your lab images if no longer needed with `sudo docker image rm inventory-django:1.0 inventory-django:2.0` (skip tags not built; other aliases may retain an image). Never use global prune on a shared lab host.

## Participant checkpoint

Explain: Why no Python installation on host? Why did both containers use port 8000? Why was data retained after stop but lost after rm? What did the named volume change? Why could NGINX resolve app? Why did we stop publishing Django? Why did rebuilding not update an existing container? What happens when Compose down runs? Which part is stored in the registry and which part is not?

Official references: https://docs.docker.com/get-started/ ; https://docs.docker.com/compose/how-tos/networking/ ; https://docs.docker.com/reference/cli/docker/compose/down/ ; https://www.djangoproject.com/download/ .
