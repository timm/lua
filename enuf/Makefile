# vim: ts=8 noexpandtab :
include ../Makefile

Mods := lib.lua stats.lua data.lua
PyMods := enuf_eg.py
Luas ?= lua luajit
Pys  ?= python3 pypy3

test: ## run every file's own tests, on each Lua
	@for l in $(Luas); do for f in $(Mods); do \
	  $$l $$f --all > /dev/null || { echo "FAIL $$l $$f"; exit 1; }; \
	  echo "ok   $$l $$f"; done; done
	@for p in $(Pys); do for f in $(PyMods); do \
	  $$p -B $$f --all > /dev/null || { echo "FAIL $$p $$f"; exit 1; }; \
	  echo "ok   $$p $$f"; done; done

# y.py prints as one page of 4 columns; form feeds in it start columns
~/tmp/y.pdf : Cols = 4
~/tmp/y.pdf : Font = 4
