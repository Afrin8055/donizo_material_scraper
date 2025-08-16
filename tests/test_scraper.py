import os
import json
import pytest
from scraper import scrape_category, load_config

def test_config_load():
    cfg = load_config("config/scraper_config.yaml")
    assert "categories" in cfg
    assert "selectors" in cfg

def test_scraper_structure():
    cfg = load_config("config/scraper_config.yaml")
    category = list(cfg["categories"].keys())[0]
    url = cfg["categories"][category]
    items = scrape_category(category, url, cfg["selectors"])
    if items:
        item = items[0]
        assert "name" in item
        assert "price" in item
        assert "url" in item
