.PHONY: run test test-ao browser workflow stream load idle codex-pilot ubm-venv run-ubm test-ubm
run:
	python3 -m brainhub --ao-lab .brainhub/bin/ao

test:
	python3 -m unittest discover -s tests -v

test-ao:
	BRAINHUB_AO=.brainhub/bin/ao python3 -m unittest discover -s tests -v

browser:
	npm run test:browser

workflow:
	npm run test:workflow

stream:
	npm run test:stream

load:
	npm run test:load

idle:
	python3 output/testing/idle.py

codex-pilot:
	python3 output/testing/codex-pilot.py

ubm-venv:
	uv venv --python 3.12 .venv-ubm && uv pip install --python .venv-ubm/bin/python universal-brain

run-ubm:
	.venv-ubm/bin/python -m brainhub --decoder universal-brain --ubm-model tiny

test-ubm:
	BRAINHUB_TEST_UBM=1 .venv-ubm/bin/python -m unittest tests/test_universal_brain.py -v
