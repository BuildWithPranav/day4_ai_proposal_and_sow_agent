.PHONY: install install-dev run worker test lint clean

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt -r requirements-dev.txt

run:
	uvicorn app.main:app --reload

worker:
	celery -A app.tasks.celery_app.celery_app worker --loglevel=INFO

test:
	pytest -q

clean:
	find . -type d -name '__pycache__' -prune -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
