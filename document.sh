#!/usr/bin/env bash

cd docs
make clean
cd ..
sphinx-apidoc -f -o docs/source/ .
cd docs
make html

