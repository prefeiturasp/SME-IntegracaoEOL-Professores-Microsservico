SPHINXBUILD ?= sphinx-build
SOURCEDIR = docs
BUILDDIR = docs/_build

COMPOSE = docker compose -f docker-compose-dev.yml
RUN = $(COMPOSE) run --rm professores

.PHONY: help html clean

help:
	@$(SPHINXBUILD) -M help "$(SOURCEDIR)" "$(BUILDDIR)"
	@echo ""
	@echo "Uso: make <comando>"
	@echo ""
	@echo "Execução"
	@echo "  make run       — sobe o serviço em modo dev (porta 8002, debugpy 5679)"
	@echo "  make build     — rebuild da imagem dev"
	@echo "  make stop      — para e remove containers"
	@echo ""
	@echo "Qualidade"
	@echo "  test                   Roda testes unitários"
	@echo "  coverage               Roda cobertura de testes (coverage report) (mínimo 90%)"

html:
	$(SPHINXBUILD) -b html "$(SOURCEDIR)" "$(BUILDDIR)/html"

clean:
	rm -rf "$(BUILDDIR)"

# ------------------------------------------------------------
# Qualidade
# ------------------------------------------------------------

test:
	$(RUN) sh -c "python -m coverage run -m pytest"

coverage:
	$(RUN) sh -c "python -m coverage report --show-missing --fail-under=90"

run:
	$(COMPOSE) up

build:
	$(COMPOSE) up --build

stop:
	$(COMPOSE) down