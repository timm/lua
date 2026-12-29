# vim: ts=8 noexpandtab :
include ../Makefile

Mods := lib.lua stats.lua data.lua
Luas ?= lua luajit

check: ## run every file's own tests, on each Lua
	for l in $(Luas); do for f in $(Mods); do \
	  $$l $$f --all > /dev/null || { echo "FAIL $$l $$f"; exit 1; }; \
	  echo "ok   $$l $$f"; done; done
