# vim: ts=8 noexpandtab :
include ../Makefile

Mods := lib.lua stats.lua data.lua tree.lua points.lua
Luas ?= lua luajit
Pys  ?= python3 pypy3

test: ## run every file's own tests, on each Lua
	@for l in $(Luas); do for f in $(Mods); do \
	  $$l $$f --all > /dev/null || { echo "FAIL $$l $$f"; exit 1; }; \
	  echo "ok   $$l $$f"; done; done
	@for p in $(Pys); do for f in $(Mods:.lua=.py); do \
	  $$p -B $$f --all > /dev/null || { echo "FAIL $$p $$f"; exit 1; }; \
	  echo "ok   $$p $$f"; done; done

wins: ## mean win, 5x2, of each optimize csv; sorted
	@find ~/gits/moot/optimize -name '*.csv' | \
	  xargs -P 8 -I{} luajit tree.lua --file {} --wins | sort -n | fmt
