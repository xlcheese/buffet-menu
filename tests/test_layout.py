"""Where the menus go in the rows: lined up, and packed. Without a display: pretend menus of known heights."""
import types
import unittest

from tests import ROOT  # noqa: F401  (sets up the temporary folders first)
import buffet

ITEM = 20   # an item's height


class Item:
    def get_preferred_height(self):
        return ITEM, ITEM


class Menu:
    """A pretend menu of this many items."""
    def __init__(self, items):
        self.items = [Item() for _ in range(items)]

    def get_preferred_height(self):
        return len(self.items) * ITEM, len(self.items) * ITEM


def menu_of(*lengths, rows=buffet.ROWS_PACKED):
    menu = types.SimpleNamespace(columns=[Menu(n) for n in lengths], rows=rows)
    menu.positions = lambda per_row: buffet.BuffetMenu.positions(menu, per_row)
    menu.packed_positions = lambda per_row: buffet.BuffetMenu.packed_positions(menu, per_row)
    return menu


def column_heights(lengths, places, per_row):
    heights = [0] * per_row
    for length, (_depth, column) in zip(lengths, places):
        heights[column] += length
    return heights


class LinedUp(unittest.TestCase):

    def test_one_row(self):
        self.assertEqual(buffet.BuffetMenu.positions(menu_of(5, 5, 5), 3), [(0, 0), (0, 1), (0, 2)])

    def test_short_last_row_lines_up_on_the_right(self):
        # Xed's 7 menus, 4 per row: the last row's 3 under the 3 on the right
        self.assertEqual(buffet.BuffetMenu.positions(menu_of(*[5] * 7), 4),
                         [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (1, 3)])

    def test_one_per_row(self):
        self.assertEqual(buffet.BuffetMenu.positions(menu_of(3, 3, 3), 1), [(0, 0), (1, 0), (2, 0)])


class Packed(unittest.TestCase):

    def test_first_row_stays_in_order(self):
        menu = menu_of(20, 3, 3, 8, 8, 8)
        places = buffet.BuffetMenu.packed_positions(menu, 3)
        self.assertEqual([column for _depth, column in places[:3]], [0, 1, 2])

    def test_goes_under_the_shortest_column(self):
        # A long menu on the right, where the short last row lines up: the menu after it goes under a short one
        lengths = (3, 3, 20, 8)
        places = buffet.BuffetMenu.packed_positions(menu_of(*lengths), 3)
        self.assertEqual(places[3], (1, 1))
        self.assertLess(max(column_heights(lengths, places, 3)),
                        max(column_heights(lengths, buffet.BuffetMenu.positions(menu_of(*lengths), 3), 3)))

    def test_small_saving_is_not_worth_it(self):
        # Moving would save less than PACKED_TOLERANCE_ITEMS items: plain stacking
        lengths = (6, 5, 5, 4, 4, 4)
        menu = menu_of(*lengths)
        self.assertEqual(buffet.BuffetMenu.packed_positions(menu, 3), buffet.BuffetMenu.positions(menu, 3))

    def test_never_taller_than_plain_stacking(self):
        for lengths in ((20, 3, 3, 8, 8), (12, 12, 1, 15, 2, 9, 4), (5, 30, 5, 5, 5, 5, 5), (1, 2, 3, 4, 5, 6, 7, 8)):
            for per_row in range(1, len(lengths) + 1):
                menu = menu_of(*lengths)
                packed = column_heights(lengths, buffet.BuffetMenu.packed_positions(menu, per_row), per_row)
                plain = column_heights(lengths, buffet.BuffetMenu.positions(menu, per_row), per_row)
                self.assertLessEqual(max(packed), max(plain), (lengths, per_row))

    def test_every_menu_placed_once(self):
        lengths = (12, 12, 1, 15, 2, 9, 4, 7, 3, 6, 11)   # Code::Blocks' 11 menus, near enough
        places = buffet.BuffetMenu.packed_positions(menu_of(*lengths), 4)
        self.assertEqual(len(places), len(lengths))
        self.assertEqual(len(set(places)), len(lengths))
        for column in range(4):
            depths = sorted(depth for depth, place in places if place == column)
            self.assertEqual(depths, list(range(len(depths))))

    def test_placed_follows_the_rows_setting(self):
        lengths = (20, 3, 3, 8, 8)
        packed = menu_of(*lengths)
        lined = menu_of(*lengths, rows=buffet.ROWS_LINED)
        self.assertEqual(buffet.BuffetMenu.placed(packed, 3), buffet.BuffetMenu.packed_positions(packed, 3))
        self.assertEqual(buffet.BuffetMenu.placed(lined, 3), buffet.BuffetMenu.positions(lined, 3))


if __name__ == "__main__":
    unittest.main()
