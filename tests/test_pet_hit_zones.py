"""Hit zone math for head pat vs cheek rub vs body drag."""

from pet_hit_zones import pointer_hit_zone
from settings.core import CHEEK_ZONE_END_RATIO, HEAD_ZONE_END_RATIO


def test_pointer_hit_zone_boundaries() -> None:
    assert pointer_hit_zone(0.0) == "head"
    assert pointer_hit_zone(HEAD_ZONE_END_RATIO) == "head"
    assert pointer_hit_zone(HEAD_ZONE_END_RATIO + 0.01) == "cheek"
    assert pointer_hit_zone(CHEEK_ZONE_END_RATIO) == "cheek"
    assert pointer_hit_zone(CHEEK_ZONE_END_RATIO + 0.01) == "body"
    assert pointer_hit_zone(1.0) == "body"