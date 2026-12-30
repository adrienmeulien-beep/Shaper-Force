CXX ?= c++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Wpedantic
BUILD_DIR ?= build

.PHONY: all test clean

all: test

test:
	@echo "No tests implemented yet"

clean:
	@rm -rf "$(BUILD_DIR)"
