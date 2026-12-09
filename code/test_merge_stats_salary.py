"""
Reilly Ullman and Sam Cassese
CSE 163 final project
Tests for merge_stats_salary.py

Each test builds a small, hand-made dataset where we worked out the
correct answer by hand, runs one function from merge_stats_salary.py on
it, and checks the result with assert statements.

Usage:
  python test_merge_stats_salary.py
"""
import math

import numpy as np
import pandas as pd

from merge_stats_salary import (attach_salary, build_batters,
                                build_pitchers, combine_traded,
                                decimal_to_ip, ip_to_decimal, norm_name,
                                round_half_up)


def assert_close(expected, actual, tol=0.001):
    """Check that two numbers are equal up to a small rounding tolerance."""
    assert math.isclose(expected, actual, abs_tol=tol), \
        f'expected {expected}, got {actual}'


def salary_table():
    """Small fake Spotrac salary table used by several tests."""
    return pd.DataFrame({
        'player': ['José Ramírez', 'Max Muncy', 'Max Muncy',
                   'Nathan Pearson', 'Luis Robert Jr.'],
        'team': ['CLE', 'LAD', 'ATH', 'TOR', 'CHW'],
        'position': ['3B', '3B', 'SS', 'RP', 'CF'],
        'cap_total': [25000000, 10000000, 780000, 1500000, 15000000],
        'spotrac_id': [1, 2, 3, 4, 5],
    })


def test_norm_name():
    """Names should match across sites despite accents, periods,
    apostrophes, hyphens, and suffixes like Jr."""
    assert norm_name('José Ramírez') == 'jose ramirez'
    assert norm_name('T.J. Rumfield') == 'tj rumfield'
    assert norm_name('Luis Robert Jr.') == 'luis robert'
    assert norm_name("Travis d'Arnaud") == 'travis darnaud'
    assert norm_name('Isiah Kiner-Falefa') == 'isiah kiner falefa'
    assert norm_name('Ken Griffey III') == 'ken griffey'
    # Extra spaces and capital letters should not matter
    assert norm_name('  PETE   Crow-Armstrong ') == 'pete crow armstrong'


def test_ip_conversions():
    """Baseball innings notation (.1 = 1/3, .2 = 2/3) should convert to
    real innings and back without changing the value."""
    assert_close(162.0, ip_to_decimal(162.0))
    assert_close(162 + 1 / 3, ip_to_decimal(162.1))
    assert_close(162 + 2 / 3, ip_to_decimal(162.2))
    assert_close(0.2, decimal_to_ip(2 / 3))
    assert_close(5.1, decimal_to_ip(5 + 1 / 3))
    # Converting back and forth should return the original value
    for ip in [0.0, 0.1, 0.2, 85.0, 193.2]:
        assert_close(ip, decimal_to_ip(ip_to_decimal(ip)))


def test_round_half_up():
    """Rates should round the way baseball sites do (halves round up),
    not the way pandas' round() does."""
    assert_close(6.08, round_half_up(6.075, 2))
    assert_close(0.334, round_half_up(0.3335, 3))
    assert_close(0.333, round_half_up(0.3334, 3))


def test_combine_traded():
    """A traded player's rows should be added together into one row,
    while two different players who share a name stay separate."""
    df = pd.DataFrame({
        'Player': ['Trade Guy', 'Trade Guy', 'Max Muncy', 'Max Muncy'],
        'Age': [30, 30, 35, 23],
        'Team': ['ATL', 'PIT', 'LAD', 'ATH'],
        'Pos': ['OF', '1B', '3B', 'SS'],
        'G': [20, 60, 100, 90],
        'HR': [3, 7, 20, 10],
    })
    result = combine_traded(df, ['G', 'HR'])
    assert len(result) == 3

    traded = result[result['Player'] == 'Trade Guy'].iloc[0]
    assert traded['G'] == 80
    assert traded['HR'] == 10
    # Team with the most games is listed first, and his position is the
    # one he played for that team
    assert traded['Team'] == 'PIT/ATL'
    assert traded['Pos'] == '1B'

    # The two Max Muncys have different ages, so they are not combined
    muncys = result[result['Player'] == 'Max Muncy']
    assert len(muncys) == 2
    assert sorted(muncys['HR']) == [10, 20]


def test_attach_salary():
    """Salaries should go to the right player: exact name match, team
    used to separate players who share a name, nickname fallback, and
    blank salary when there is no match."""
    stats = pd.DataFrame({
        'Player': ['Jose Ramirez', 'Max Muncy', 'Max Muncy',
                   'Nate Pearson', 'Luis Robert', 'Nobody Real'],
        'Team': ['CLE', 'LAD', 'ATH', 'TOR', 'NYM/CHW', 'SEA'],
    })
    result = attach_salary(stats, salary_table())
    assert len(result) == 6

    salaries = dict(zip(result['Player'] + ' ' + result['Team'],
                        result['cap_total']))
    # Accents in only one dataset
    assert salaries['Jose Ramirez CLE'] == 25000000
    # Same name, matched by team
    assert salaries['Max Muncy LAD'] == 10000000
    assert salaries['Max Muncy ATH'] == 780000
    # Nickname fallback (Nate vs Nathan, same last name and team)
    assert salaries['Nate Pearson TOR'] == 1500000
    # "Jr." in only one dataset, traded player matched on either team
    assert salaries['Luis Robert NYM/CHW'] == 15000000
    # No match: player is kept, salary is blank
    assert np.isnan(salaries['Nobody Real SEA'])


def test_build_batters():
    """Rate stats for a traded batter should be recalculated from his
    combined totals, not averaged."""
    bat = pd.DataFrame({
        'Player': ['Trade Guy', 'Trade Guy'],
        'Team': ['ATL', 'PIT'],
        'Pos': ['OF', 'OF'],
        'Age': [28, 28],
        'G': [10, 30],
        'AB': [40, 100], 'R': [5, 15], 'H': [10, 30], '2B': [2, 5],
        '3B': [0, 1], 'HR': [1, 4], 'RBI': [4, 12], 'SB': [0, 2],
        'CS': [0, 1], 'BB': [5, 10], 'SO': [8, 20], 'SH': [0, 1],
        'SF': [1, 1], 'HBP': [0, 2],
    })
    salary = pd.DataFrame({
        'player': ['Trade Guy'], 'team': ['PIT'], 'position': ['OF'],
        'cap_total': [2000000], 'spotrac_id': [9],
    })
    result = build_batters(bat, salary)
    assert len(result) == 1
    row = result.iloc[0]

    # Worked out by hand from the combined totals:
    # H = 40, AB = 140, BB = 15, HBP = 2, SF = 2, SH = 1
    # PA = 140 + 15 + 2 + 2 + 1 = 160
    # AVG = 40 / 140 = .286
    # OBP = (40 + 15 + 2) / (140 + 15 + 2 + 2) = 57 / 159 = .358
    # Singles = 40 - 7 - 1 - 5 = 27
    # Total bases = 27 + 2(7) + 3(1) + 4(5) = 64
    # SLG = 64 / 140 = .457, OPS = .358 + .457 = .815
    assert row['PA'] == 160
    assert row['Team'] == 'PIT/ATL'
    assert_close(0.286, row['AVG'])
    assert_close(0.358, row['OBP'])
    assert_close(0.457, row['SLG'])
    assert_close(0.815, row['OPS'])
    assert row['cap_total'] == 2000000


def test_build_pitchers():
    """ERA should use real innings, roles should come from how a pitcher
    was used, and Ohtani should be labeled a starter."""
    pit = pd.DataFrame({
        'Player': ['Starter A', 'Reliever B', 'Shohei Ohtani'],
        'Team': ['SEA', 'SEA', 'LAD'],
        'Age': [27, 30, 32],
        'G': [30, 60, 150],
        'GS': [30, 0, 14],
        'CG': [0, 0, 0], 'SHO': [0, 0, 0],
        'IP': [180.1, 60.2, 70.0],
        'H': [150, 50, 55], 'ER': [60, 20, 21], 'K': [200, 70, 80],
        'BB': [50, 20, 25], 'HR': [20, 5, 8], 'W': [12, 4, 6],
        'L': [8, 3, 3], 'SV': [0, 10, 0], 'BS': [0, 2, 0],
        'HLD': [0, 15, 0],
    })
    result = build_pitchers(pit, salary_table())
    roles = dict(zip(result['Player'], result['Role']))
    assert roles['Starter A'] == 'SP'
    assert roles['Reliever B'] == 'RP'
    # Only 14 of his 150 games were starts, but he only pitched in those
    assert roles['Shohei Ohtani'] == 'SP'

    starter = result[result['Player'] == 'Starter A'].iloc[0]
    # 180.1 innings = 180 1/3 real innings
    # ERA = 9 * 60 / 180.333 = 2.99 (using 180.1 directly would give 3.00)
    assert_close(180 + 1 / 3, starter['IP_decimal'])
    assert_close(2.99, starter['ERA'])
    # WHIP = (50 + 150) / 180.333 = 1.11
    assert_close(1.11, starter['WHIP'])


def main():
    test_norm_name()
    test_ip_conversions()
    test_round_half_up()
    test_combine_traded()
    test_attach_salary()
    test_build_batters()
    test_build_pitchers()
    print('All tests passed!')


if __name__ == '__main__':
    main()
