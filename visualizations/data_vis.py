'''
Reilly Ullman and Sam Cassese
CSE 163 final project
Moneyball data visualizations
'''

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# batters_with_salary
batters = pd.read_csv('batters_with_salary.csv')
batters['Team'] = batters['Team'].str.split('/').str[0]
filtered_batters = batters[batters['PA'] > 130]
print(filtered_batters[filtered_batters['OPS'] > 0.9])
print(filtered_batters[(filtered_batters['cap_total'] > 40000000) &
                       (filtered_batters['OPS'] < 0.719)])

# 0.719 is the league average OPS

# scatter plot
fig, ax = plt.subplots(figsize=(10, 8))
mlb_abbr_colors = {
    'BAL': '#DF4601',
    'BOS': '#BD3039',
    'NYY': '#0C2340',
    'TB': '#092C5C',
    'TOR': '#134A8E',
    'CHW': '#27251F',
    'CLE': '#E31937',
    'DET': '#0C2340',
    'KC': '#004687',
    'MIN': '#002B5C',
    'ATH': '#003831',
    'HOU': '#002D62',
    'LAA': '#BA0021',
    'SEA': '#005C5C',
    'TEX': '#003278',
    'ATL': '#CE1141',
    'MIA': '#00A3E0',
    'NYM': '#002D72',
    'PHI': '#E81828',
    'WSH': '#AB0003',
    'CHC': '#0E3386',
    'CIN': '#C6011F',
    'MIL': '#FFCE1B',
    'PIT': '#27251F',
    'STL': '#C41E3A',
    'ARI': '#A71930',
    'COL': '#8A00C4',
    'LAD': '#005A9C',
    'SD': '#2F241D',
    'SF': '#FD5A1E',
}
sns.scatterplot(data=filtered_batters, x='OPS', y='cap_total', hue='Team',
                palette=mlb_abbr_colors, ax=ax)
plt.legend(title="Team", fontsize=8, title_fontsize=9, ncols=2)
ax.set_title('Offensive production vs salary')
ax.set_ylabel('Salary (tens of millions)')
plt.savefig('batters_ability_vs_salary.png')
plt.close()

# pie chart
salary_by_position = batters.groupby('Pos')['cap_total'].sum()
plt.figure(figsize=(6, 6))
palette = sns.color_palette('colorblind')
plt.pie(salary_by_position, labels=salary_by_position.index, autopct='%1.1f%%',
        colors=palette)

plt.title('Salary Distribution by Position')
plt.axis('equal')
plt.savefig('salary_distribution_by_pos')
plt.close()

# pitchers_with_salary
pitchers = pd.read_csv('pitchers_with_salary.csv')
pitchers['Team'] = pitchers['Team'].str.split('/').str[0]
# filter out pitchers with low innings pitched, their ERA is insignificant
filtered_pitchers = pitchers[pitchers['IP'] > 81]
underpaid = filtered_pitchers[(filtered_pitchers['ERA'] < 2) &
                              (filtered_pitchers['cap_total'] < 10000000)]
overpaid = filtered_pitchers[(filtered_pitchers['ERA'] > 4.5) &
                             (filtered_pitchers['cap_total'] > 20000000)]
print(underpaid)
print(overpaid)

# scatter plot
fig, ax = plt.subplots(figsize=(10, 8))
sns.scatterplot(data=filtered_pitchers, x='ERA', y='cap_total', hue='Team',
                palette=mlb_abbr_colors, ax=ax)
plt.legend(title="Team", fontsize=8, title_fontsize=9, ncols=2)
ax.set_title('Earned runs average vs salary')
ax.set_ylabel('Salary (tens of millions)')
plt.savefig('pitchers_ability_vs_salary.png')
plt.close()

# pie

salary_by_position_p = pitchers.groupby('Role')['cap_total'].sum()
plt.figure(figsize=(6, 6))
palette = sns.color_palette('colorblind')
plt.pie(salary_by_position_p, labels=salary_by_position_p.index,
        autopct='%1.1f%%', colors=palette)

plt.title('Salary Distribution by Position (Start vs relief)')
plt.axis('equal')
plt.savefig('salary_distribution_by_pos_svr')
plt.close()

# team_payroll
mlb_team_colors_fullname = {
    'Baltimore Orioles': '#DF4601',
    'Boston Red Sox': '#BD3039',
    'New York Yankees': '#0C2340',
    'Tampa Bay Rays': '#092C5C',
    'Toronto Blue Jays': '#134A8E',
    'Chicago White Sox': '#27251F',
    'Cleveland Guardians': '#E31937',
    'Detroit Tigers': '#0C2340',
    'Kansas City Royals': '#004687',
    'Minnesota Twins': '#002B5C',
    'Athletics': '#003831',
    'Houston Astros': '#002D62',
    'Los Angeles Angels': '#BA0021',
    'Seattle Mariners': '#005C5C',
    'Texas Rangers': '#003278',
    'Atlanta Braves': '#CE1141',
    'Miami Marlins': '#00A3E0',
    'New York Mets': '#002D72',
    'Philadelphia Phillies': '#E81828',
    'Washington Nationals': '#AB0003',
    'Chicago Cubs': '#0E3386',
    'Cincinnati Reds': '#C6011F',
    'Milwaukee Brewers': '#FFCE1B',
    'Pittsburgh Pirates': '#27251F',
    'St. Louis Cardinals': '#C41E3A',
    'Arizona Diamondbacks': '#A71930',
    'Colorado Rockies': '#8A00C4',
    'Los Angeles Dodgers': '#005A9C',
    'San Diego Padres': '#2F241D',
    'San Francisco Giants': '#FD5A1E',
}
teams = pd.read_csv('team_payroll.csv', thousands=',')
teams['team payroll'] = teams['team payroll'].astype(int)
fig, ax = plt.subplots(figsize=(10, 8))
sns.scatterplot(data=teams, x='team payroll', y='w', hue='team',
                palette=mlb_team_colors_fullname, ax=ax)
sns.regplot(
    data=teams,
    x='team payroll',
    y='w',
    scatter=False,  # Prevents drawing duplicate dots
    ax=ax,
    color='black',  # Or 'gray' / '--' via line_kws
    line_kws={'linestyle': '--', 'linewidth': 1.5, 'label': 'Trendline'},
    ci=None
)
plt.legend(title="Team", fontsize=7, title_fontsize=8, ncols=3)
ax.set_title('Team payroll vs wins')
ax.set_ylabel('Wins')
ax.set_xlabel('Team payroll (hundreds of millions)')
plt.savefig('payroll_vs_wins.png')
plt.close()

teams['year_diff'] = teams['team payroll'] - teams['last year payroll']
sorted_teams = teams.sort_values(by='year_diff', ascending=False)
top_5 = sorted_teams.nlargest(5, 'year_diff')
bottom_5 = sorted_teams.nsmallest(5, 'year_diff')
fig, [ax1, ax2] = plt.subplots(2, 1, figsize=(11, 9))
sns.barplot(ax=ax1, data=top_5, x='year_diff', y='team', hue='team',
            palette=mlb_team_colors_fullname)
sns.barplot(ax=ax2, data=bottom_5, x='year_diff', y='team', hue='team',
            palette=mlb_team_colors_fullname)
ax1.set_title('Top 5 Payroll increases')
ax1.set_xlabel(
    'Difference between last year and this year '
    '(hundreds of millions)'
)
ax2.set_title('Bottom 5 Payroll increases')
ax2.set_xlabel('Difference between last year and this year (tens of millions)')
ax1.tick_params(axis="y", labelsize=8)
ax2.tick_params(axis="y", labelsize=8)
plt.savefig('Top 5 and bottom 5 payroll increases by team')
plt.close()
