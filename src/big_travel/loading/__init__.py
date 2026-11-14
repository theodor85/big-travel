"""Content loading: DSL and asset files → data structures."""

from big_travel.loading.assets import AssetLoader
from big_travel.loading.location_parser import LocationData, location_path, parse_location

__all__ = ["AssetLoader", "LocationData", "location_path", "parse_location"]
