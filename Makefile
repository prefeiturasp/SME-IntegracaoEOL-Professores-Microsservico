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
	@echo "Qualidade"
	@echo "  test                   Roda testes unitários"
	@echo "  coverage               Roda cobertura de testes (coverage report) (mínimo 90%)"
	@echo ""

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