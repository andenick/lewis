.PHONY: all fetch process validate

all: fetch process validate

fetch:
	python scripts/L01_fetch_worldbank_wdi.py
	python scripts/L02_fetch_fred_trade.py
	python scripts/L03_fetch_bea_iip.py

process:
	python scripts/P01_construct_wb_panels.py
	python scripts/P02_construct_fred_trade.py
	python scripts/P03_construct_bea_iip.py

validate:
	python scripts/V01_validate.py
