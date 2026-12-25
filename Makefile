.PHONY: run test test-ao browser workflow stream load idle codex-pilot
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
