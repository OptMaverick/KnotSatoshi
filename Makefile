PYTHON ?= python3
SRC ?= build/knot-satoshi-core

.PHONY: doctor test genesis prepare verify build lab e2e stop reset

doctor:
	$(PYTHON) knot_satoshi.py doctor

test:
	$(PYTHON) -m unittest discover -s tests -v

genesis:
	$(PYTHON) knot_satoshi.py genesis

prepare:
	$(PYTHON) knot_satoshi.py prepare --output $(SRC)

verify:
	$(PYTHON) knot_satoshi.py verify --source $(SRC)

build:
	./scripts/build_linux.sh $(SRC)

lab:
	./scripts/lab_start.sh $(SRC)
	./scripts/lab_verify.sh $(SRC)

e2e:
	./scripts/lab_e2e.sh $(SRC)

stop:
	./scripts/lab_stop.sh $(SRC)

reset:
	./scripts/lab_reset.sh $(SRC)
