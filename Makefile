CXX ?= c++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Wpedantic
PYTHON ?= python3
SDK := sdk
PLUGIN := plugins/Shaper
BUILD_DIR := build

.PHONY: all plugin test package clean

all: plugin

plugin:
	$(PYTHON) $(SDK)/tools/build.py $(PLUGIN) --target all

test:
	@mkdir -p $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) -I$(SDK)/framework -I$(PLUGIN)/src $(PLUGIN)/tests/shaper_test.cpp -ldl -pthread -o $(BUILD_DIR)/shaper_test
	$(BUILD_DIR)/shaper_test

package: plugin
	$(PYTHON) $(SDK)/tools/package.py $(PLUGIN)

clean:
	@rm -rf $(BUILD_DIR) $(PLUGIN)/build
