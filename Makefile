NAME		= pac-man.py
CONFIG		= config.json
UV			= uv
PYTHON		= $(UV) run python3

.PHONY: all install run debug clean lint lint-strict

all: install

install:
	$(UV) sync

run:
	$(PYTHON) $(NAME) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(NAME) $(CONFIG)

clean:
	@rm -rf __pycache__ .mypy_cache .pytest_cache
	@find . -type d -name "__pycache__" -exec rm -rf {} +

fclean: clean
	@rm -rf .venv/
	@rm uv.lock

lint:
	$(UV) run flake8
	$(UV) run mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs .

lint-strict:
	$(UV) run flake8
	$(UV) run mypy --strict .