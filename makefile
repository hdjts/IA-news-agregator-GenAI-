COMPOSE = docker compose --env-file ./docker/.env -f ./docker/docker-compose.yml

#pour demarer postgresql
up:
	$(COMPOSE) up -d
#pour arreter postgresql
down:
	$(COMPOSE) down
#pour verifier l'etat du containers
ps:
	$(COMPOSE) ps
#pour afficher les logs du containers
logs:
	$(COMPOSE) logs -f


#setup
#installe/synchronise les dépendances
sync:
	uv sync
#démarre PostgreSQL
db-up:
	$(COMPOSE) up -d
#arrete PostgreSQL
db-down:
	$(COMPOSE) down
#verifie l'état du containers PostgreSQL
db-status:
	$(COMPOSE) ps
#affiche les logs du containers PostgreSQL
db-logs:
	$(COMPOSE) logs -f
#crée les tables dans la base de données
tables:
	$(PYTHON) -m app.database.create_tables


# Pipeline
scrape:
	$(PYTHON) -m app.runner

#récupère les transcripts
youtube:
	$(PYTHON) -m app.services.process_youtube
#récupère le Markdown
anthropic:
	$(PYTHON) -m app.services.process_anthropic
#génère les digests avec Gemini
digest:
	$(PYTHON) -m app.services.process_digest
#classe les digests
curator:
	$(PYTHON) -m app.services.process_curator
#génère et envoie l'email
email:
	$(PYTHON) -m app.services.process_email



# Full pipeline
#lance tout le pipeline
pipeline:
	$(PYTHON) -m app.runner
	$(PYTHON) -m app.services.process_youtube
	$(PYTHON) -m app.services.process_anthropic
	$(PYTHON) -m app.services.process_digest
	$(PYTHON) -m app.services.process_curator
	$(PYTHON) -m app.services.process_email