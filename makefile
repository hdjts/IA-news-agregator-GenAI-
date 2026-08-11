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