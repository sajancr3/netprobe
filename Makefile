.PHONY: install test test-functional test-regression test-resilience lab-up lab-down

install:
	pip install -r requirements.txt

test: test-functional test-regression

test-functional:
	python -m robot --outputdir reports/functional robot/functional/

test-regression:
	python -m robot --outputdir reports/regression robot/regression/

test-resilience:
	# requires root/CAP_NET_ADMIN, use sudo -E to keep the venv on PATH
	sudo -E python -m robot --outputdir reports/resilience robot/resilience/

lab-up:
	cd docker && docker compose build && docker compose up -d server router
	sleep 2
	docker compose -f docker/docker-compose.yml run --rm client

lab-down:
	cd docker && docker compose down
