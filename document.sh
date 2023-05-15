#!/usr/bin/env bash

mkdir -p docs/source/_static
cd docs
make clean
cd ..
sphinx-apidoc -f -o docs/source/ .
cd docs
make html
make latexpdf

