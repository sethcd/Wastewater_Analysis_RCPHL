ENV_NAME = wastewater-env
VERSION = 1.0

.PHONY: environment package clean

environment:
	conda env create -f environment.yaml

package:
	conda run -n $(ENV_NAME) python -m PyInstaller \
		--onefile \
		--windowed \
		--name WastewaterAnalysis \
		--add-data "assets;assets" \
		--collect-all customtkinter \
		--hidden-import PIL._tkinter_finder \
		src/gui.py

clean:
	rm -rf build dist *.spec