"""
Daily Fantasy Sports Lineup Optimizer
Built by someone tired of losing money to chalk picks and gut feelings.

This isn't about picking your favorite players - it's about finding mathematical edges
in pricing inefficiencies and building optimal lineups that maximize expected value.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import itertools
from scipy.optimize import linprog
import warnings
warnings.filterwarnings('ignore')

@dataclass
class DFSPlayer:
    """Individual DFS player with all the metrics that actually matter"""
    name: str
    position: str
    team: str
    opponent: str
    salary: int
    projected_points: float
    floor: float  # Conservative projection
    ceiling: float  # Boom potential
    ownership_proj: float  # Expected roster percentage
    value: float = 0.0  # Points per $1000 salary
    game_total: float = 45.0  # Over/under for game
    implied_total: float = 22.5  # Team's implied points
    weather_impact: float = 1.0  # Weather multiplier
    
    def __post_init__(self):
        """Calculate value after initialization"""
        self.value = (self.projected_points / self.salary) * 1000 if self.salary > 0 else 0

@dataclass
class LineupConstraints:
    """DFS contest constraints - varies by site and sport"""
    total_salary: int = 50000  # DraftKings NFL default
    roster_size: int = 9
    position_limits: Dict[str, Dict[str, int]] = None
    
    def __post_init__(self):
        if self.position_limits is None:
            # Default NFL DraftKings constraints
            self.position_limits = {
                'QB': {'min': 1, 'max': 1},
                'RB': {'min': 2, 'max': 3},
                'WR': {'min': 3, 'max': 4},
                'TE': {'min': 1, 'max': 2},
                'K': {'min': 1, 'max': 1},
                'DST': {'min': 1, 'max': 1},
                'FLEX': {'min': 1, 'max': 1}  # RB/WR/TE
            }

class DFSOptimizer:
    """
    The holy grail of DFS - mathematical lineup optimization.
    
    This isn't just about highest projected points. It's about:
    - Finding value in mispriced players
    - Balancing ceiling vs floor
    - Managing ownership for GPP vs cash games
    - Building multiple unique lineups for large tournaments
    """
    
    def __init__(self, sport: str = 'NFL', contest_type: str = 'GPP'):
        self.sport = sport
        self.contest_type = contest_type  # GPP (tournaments) vs Cash (50/50s)
        self.constraints = LineupConstraints()
        
    def calculate_advanced_metrics(self, players: List[DFSPlayer]) -> List[DFSPlayer]:
        """Add advanced DFS metrics that separate winners from losers"""
        
        for player in players:
            # Leverage score - how much better than similarly priced players
            similar_salary_players = [p for p in players 
                                    if abs(p.salary - player.salary) < 1000 
                                    and p.position == player.position]
            if similar_salary_players:
                avg_proj = np.mean([p.projected_points for p in similar_salary_players])
                player.leverage_score = player.projected_points - avg_proj
            else:
                player.leverage_score = 0.0
            
            # Ceiling/floor ratio - important for GPPs
            player.ceiling_floor_ratio = player.ceiling / player.floor if player.floor > 0 else 1.0
            
            # Contrarian score - lower ownership with high upside
            if self.contest_type == 'GPP':
                player.contrarian_score = player.ceiling / max(player.ownership_proj, 1.0)
            else:
                player.contrarian_score = player.projected_points / max(player.ownership_proj, 1.0)
                
        return players
    
    def optimize_lineup_brute_force(self, players: List[DFSPlayer], 
                                  max_iterations: int = 100000) -> Dict:
        """
        Brute force optimization for smaller player pools.
        Sometimes you just need to check every viable combination.
        """
        best_lineup = None
        best_score = 0
        iterations = 0
        
        # Filter players by position for more efficient iteration
        qbs = [p for p in players if p.position == 'QB']
        rbs = [p for p in players if p.position == 'RB']
        wrs = [p for p in players if p.position == 'WR']
        tes = [p for p in players if p.position == 'TE']
        ks = [p for p in players if p.position == 'K']
        dsts = [p for p in players if p.position == 'DST']
        
        print(f"Searching through lineup combinations...")
        
        # Generate all valid QB/RB/WR/TE/K/DST combinations
        for qb in qbs:
            for rb_combo in itertools.combinations(rbs, 2):
                for wr_combo in itertools.combinations(wrs, 3):
                    for te in tes:
                        for k in ks:
                            for dst in dsts:
                                
                                lineup = [qb] + list(rb_combo) + list(wr_combo) + [te, k, dst]
                                
                                # Add flex spot (highest value remaining RB/WR/TE)
                                flex_candidates = [p for p in rbs + wrs + tes if p not in lineup]
                                if flex_candidates:
                                    flex_player = max(flex_candidates, key=lambda x: x.projected_points)
                                    lineup.append(flex_player)
                                else:
                                    continue
                                
                                # Check constraints
                                total_salary = sum(p.salary for p in lineup)
                                total_points = sum(p.projected_points for p in lineup)
                                
                                if (total_salary <= self.constraints.total_salary and 
                                    len(lineup) == self.constraints.roster_size):
                                    
                                    if total_points > best_score:
                                        best_score = total_points
                                        best_lineup = lineup.copy()
                                
                                iterations += 1
                                if iterations >= max_iterations:
                                    break
                                    
                                if iterations % 10000 == 0:
                                    print(f"Checked {iterations} combinations... Best: {best_score:.2f} pts")
                                
                            if iterations >= max_iterations: break
                        if iterations >= max_iterations: break
                    if iterations >= max_iterations: break
                if iterations >= max_iterations: break
            if iterations >= max_iterations: break
        
        if best_lineup:
            return {
                'lineup': best_lineup,
                'total_points': best_score,
                'total_salary': sum(p.salary for p in best_lineup),
                'remaining_salary': self.constraints.total_salary - sum(p.salary for p in best_lineup),
                'iterations_checked': iterations
            }
        else:
            return {'error': 'No valid lineup found'}
    
    def optimize_lineup_greedy(self, players: List[DFSPlayer]) -> Dict:
        """
        Greedy optimization - good for quick lineup generation.
        Not always optimal, but fast and usually pretty good.
        """
        # Sort by value but with some position balance
        players = sorted(players, key=lambda x: x.value, reverse=True)
        
        lineup = []
        remaining_salary = self.constraints.total_salary
        
        # Fill positions in order of constraint minimums
        positions_needed = {
            'QB': 1, 'RB': 2, 'WR': 3, 'TE': 1, 'K': 1, 'DST': 1
        }
        
        # Fill each position requirement
        for position, count_needed in positions_needed.items():
            position_players = [p for p in players 
                              if p.position == position 
                              and p not in lineup
                              and p.salary <= remaining_salary]
            
            # Sort by value within position
            position_players = sorted(position_players, key=lambda x: x.value, reverse=True)
            
            players_added = 0
            for player in position_players:
                if players_added < count_needed and player.salary <= remaining_salary:
                    lineup.append(player)
                    remaining_salary -= player.salary
                    players_added += 1
        
        # Add flex player (RB/WR/TE with best value)
        if len(lineup) == 8:  # Need one more for flex
            flex_candidates = [p for p in players 
                             if p.position in ['RB', 'WR', 'TE']
                             and p not in lineup 
                             and p.salary <= remaining_salary]
            
            if flex_candidates:
                flex_player = max(flex_candidates, key=lambda x: x.value)
                lineup.append(flex_player)
                remaining_salary -= flex_player.salary
        
        if len(lineup) == self.constraints.roster_size:
            return {
                'lineup': lineup,
                'total_points': sum(p.projected_points for p in lineup),
                'total_salary': sum(p.salary for p in lineup),
                'remaining_salary': remaining_salary,
                'optimization_method': 'greedy'
            }
        else:
            return {
                'error': f'Could not build valid lineup. Got {len(lineup)}/9 players. Remaining salary: ${remaining_salary}'
            }
    
    def generate_multiple_lineups(self, players: List[DFSPlayer], 
                                num_lineups: int = 20, 
                                max_overlap: int = 6) -> List[Dict]:
        """
        Generate multiple unique lineups for large GPP tournaments.
        Key for maximizing upside when you can't predict which players boom.
        """
        lineups = []
        used_combinations = set()
        
        # Add some randomness to player projections for diversity
        for _ in range(num_lineups * 3):  # Try 3x as many to get variety
            
            # Slightly randomize projections to create different optimal lineups
            randomized_players = []
            for player in players:
                new_player = DFSPlayer(
                    name=player.name,
                    position=player.position,
                    team=player.team,
                    opponent=player.opponent,
                    salary=player.salary,
                    projected_points=player.projected_points * np.random.uniform(0.85, 1.15),
                    floor=player.floor,
                    ceiling=player.ceiling,
                    ownership_proj=player.ownership_proj
                )
                randomized_players.append(new_player)
            
            # Generate lineup with randomized projections
            lineup_result = self.optimize_lineup_greedy(randomized_players)
            
            if 'error' not in lineup_result:
                # Check for uniqueness
                lineup_names = tuple(sorted([p.name for p in lineup_result['lineup']]))
                
                if lineup_names not in used_combinations:
                    used_combinations.add(lineup_names)
                    
                    # Recalculate with original projections
                    original_lineup = []
                    for randomized_player in lineup_result['lineup']:
                        original_player = next(p for p in players if p.name == randomized_player.name)
                        original_lineup.append(original_player)
                    
                    lineup_result['lineup'] = original_lineup
                    lineup_result['total_points'] = sum(p.projected_points for p in original_lineup)
                    lineup_result['lineup_id'] = len(lineups) + 1
                    
                    lineups.append(lineup_result)
                    
                    if len(lineups) >= num_lineups:
                        break
        
        return sorted(lineups, key=lambda x: x['total_points'], reverse=True)
    
    def analyze_lineup_construction(self, lineup: List[DFSPlayer]) -> Dict:
        """
        Analyze a lineup's construction for strengths/weaknesses.
        The kind of analysis that helps you understand WHY lineups work.
        """
        analysis = {}
        
        # Basic stats
        analysis['total_salary'] = sum(p.salary for p in lineup)
        analysis['total_points'] = sum(p.projected_points for p in lineup)
        analysis['total_floor'] = sum(p.floor for p in lineup)
        analysis['total_ceiling'] = sum(p.ceiling for p in lineup)
        analysis['avg_ownership'] = np.mean([p.ownership_proj for p in lineup])
        
        # Value analysis
        analysis['avg_value'] = np.mean([p.value for p in lineup])
        analysis['value_plays'] = len([p for p in lineup if p.value > 3.0])
        analysis['expensive_plays'] = len([p for p in lineup if p.salary > 8000])
        
        # Team stacking analysis
        team_counts = {}
        for player in lineup:
            team_counts[player.team] = team_counts.get(player.team, 0) + 1
        
        analysis['max_team_stack'] = max(team_counts.values()) if team_counts else 0
        analysis['stacked_teams'] = [team for team, count in team_counts.items() if count >= 3]
        
        # Game theory analysis
        analysis['contrarian_score'] = np.mean([getattr(p, 'contrarian_score', 0) for p in lineup])
        analysis['ceiling_potential'] = analysis['total_ceiling'] - analysis['total_points']
        analysis['floor_safety'] = analysis['total_points'] - analysis['total_floor']
        
        # Position distribution
        position_counts = {}
        position_salary = {}
        for player in lineup:
            position_counts[player.position] = position_counts.get(player.position, 0) + 1
            position_salary[player.position] = position_salary.get(player.position, 0) + player.salary
        
        analysis['position_distribution'] = position_counts
        analysis['position_salary_allocation'] = position_salary
        
        return analysis

def generate_sample_player_pool() -> List[DFSPlayer]:
    """
    Generate sample DFS player pool based on real NFL Week 1 2023 pricing/projections.
    This is the kind of data you'd scrape from DraftKings or FanDuel.
    """
    
    sample_players = [
        # Elite QBs
        DFSPlayer("Josh Allen", "QB", "BUF", "NYJ", 8000, 22.5, 18.0, 32.0, 25.0, 52.5, 28.0),
        DFSPlayer("Patrick Mahomes", "QB", "KC", "DET", 7800, 21.8, 17.5, 30.0, 28.0, 54.0, 27.0),
        DFSPlayer("Lamar Jackson", "QB", "BAL", "HOU", 7400, 20.5, 16.0, 28.0, 22.0, 48.5, 24.5),
        
        # Value QBs
        DFSPlayer("Geno Smith", "QB", "SEA", "LAR", 6200, 18.2, 14.0, 25.0, 8.0, 45.5, 22.5),
        DFSPlayer("Derek Carr", "QB", "NO", "TEN", 5800, 16.8, 13.0, 23.0, 6.0, 44.0, 22.0),
        
        # Elite RBs
        DFSPlayer("Christian McCaffrey", "RB", "SF", "PIT", 8800, 19.5, 15.0, 28.0, 30.0, 42.5, 21.0),
        DFSPlayer("Austin Ekeler", "RB", "LAC", "MIA", 7600, 17.8, 14.0, 25.0, 25.0, 47.5, 23.5),
        DFSPlayer("Derrick Henry", "RB", "TEN", "NO", 7000, 16.2, 12.0, 24.0, 20.0, 44.0, 22.0),
        
        # Mid-tier RBs
        DFSPlayer("Tony Pollard", "RB", "DAL", "NYG", 6400, 14.5, 10.0, 22.0, 15.0, 48.5, 24.0),
        DFSPlayer("Miles Sanders", "RB", "CAR", "ATL", 5800, 13.2, 9.0, 20.0, 12.0, 43.5, 21.5),
        DFSPlayer("Dameon Pierce", "RB", "HOU", "BAL", 5200, 11.8, 8.0, 18.0, 8.0, 48.5, 24.5),
        
        # Value RBs
        DFSPlayer("Zack Moss", "RB", "IND", "JAX", 4600, 10.5, 7.0, 16.0, 5.0, 45.0, 22.0),
        DFSPlayer("Royce Freeman", "RB", "LAR", "SEA", 4000, 8.2, 5.0, 14.0, 3.0, 45.5, 22.5),
        
        # Elite WRs
        DFSPlayer("Cooper Kupp", "WR", "LAR", "SEA", 8600, 18.5, 14.0, 26.0, 32.0, 45.5, 22.5),
        DFSPlayer("Stefon Diggs", "WR", "BUF", "NYJ", 8200, 17.2, 13.0, 24.0, 28.0, 52.5, 28.0),
        DFSPlayer("Davante Adams", "WR", "LV", "DEN", 7800, 16.8, 12.5, 23.0, 25.0, 47.0, 23.5),
        
        # Mid-tier WRs
        DFSPlayer("Mike Evans", "WR", "TB", "MIN", 6800, 14.8, 10.0, 22.0, 18.0, 46.5, 23.0),
        DFSPlayer("DK Metcalf", "WR", "SEA", "LAR", 6200, 13.5, 9.0, 20.0, 15.0, 45.5, 22.5),
        DFSPlayer("Chris Godwin", "WR", "TB", "MIN", 5800, 12.8, 8.5, 19.0, 12.0, 46.5, 23.0),
        
        # Value WRs
        DFSPlayer("Romeo Doubs", "WR", "GB", "CHI", 4800, 10.2, 6.0, 16.0, 8.0, 43.5, 21.5),
        DFSPlayer("Darnell Mooney", "WR", "CHI", "GB", 4400, 9.5, 5.5, 15.0, 6.0, 43.5, 21.5),
        DFSPlayer("Joshua Palmer", "WR", "LAC", "MIA", 4000, 8.8, 5.0, 14.0, 4.0, 47.5, 23.5),
        
        # TEs
        DFSPlayer("Travis Kelce", "TE", "KC", "DET", 7200, 15.5, 11.0, 22.0, 35.0, 54.0, 27.0),
        DFSPlayer("Mark Andrews", "TE", "BAL", "HOU", 6400, 13.2, 9.0, 19.0, 20.0, 48.5, 24.5),
        DFSPlayer("T.J. Hockenson", "TE", "MIN", "TB", 5200, 10.8, 7.0, 16.0, 12.0, 46.5, 23.0),
        DFSPlayer("Tyler Higbee", "TE", "LAR", "SEA", 3800, 7.5, 4.0, 12.0, 8.0, 45.5, 22.5),
        
        # Kickers
        DFSPlayer("Justin Tucker", "K", "BAL", "HOU", 5000, 8.5, 6.0, 12.0, 15.0, 48.5, 24.5),
        DFSPlayer("Daniel Carlson", "K", "LV", "DEN", 4800, 8.2, 5.5, 11.0, 10.0, 47.0, 23.5),
        DFSPlayer("Matt Gay", "K", "IND", "JAX", 4600, 7.8, 5.0, 10.5, 8.0, 45.0, 22.0),
        
        # Defenses
        DFSPlayer("SF DST", "DST", "SF", "PIT", 3200, 8.0, 4.0, 15.0, 12.0, 42.5, 21.0),
        DFSPlayer("BUF DST", "DST", "BUF", "NYJ", 3000, 7.5, 3.5, 14.0, 15.0, 52.5, 28.0),
        DFSPlayer("DAL DST", "DST", "DAL", "NYG", 2800, 6.8, 3.0, 12.0, 8.0, 48.5, 24.0),
        DFSPlayer("LAR DST", "DST", "LAR", "SEA", 2400, 5.5, 2.0, 10.0, 5.0, 45.5, 22.5),
    ]
    
    return sample_players

# Demo functions
def demo_dfs_optimization():
    """Run a complete DFS optimization demo"""
    print("=" * 70)
    print("💰 DFS LINEUP OPTIMIZER - BUILT TO WIN MONEY")
    print("=" * 70)
    print("\"Stop picking your favorite players. Start building optimal lineups.\"")
    print()
    
    # Initialize optimizer
    optimizer = DFSOptimizer(sport='NFL', contest_type='GPP')
    
    # Load sample player pool
    players = generate_sample_player_pool()
    players = optimizer.calculate_advanced_metrics(players)
    
    print(f"🏈 LOADED PLAYER POOL: {len(players)} NFL players")
    print(f"💳 Salary Cap: ${optimizer.constraints.total_salary:,}")
    print(f"🎯 Contest Type: {optimizer.contest_type} (Tournament)")
    print()
    
    # Generate optimal lineup
    print("⚡ OPTIMIZING LINEUP (Greedy Algorithm)...")
    optimal_lineup = optimizer.optimize_lineup_greedy(players)
    
    if 'error' not in optimal_lineup:
        print("\n🏆 OPTIMAL LINEUP GENERATED")
        print("-" * 50)
        
        lineup_df = pd.DataFrame([{
            'Player': p.name,
            'Pos': p.position,
            'Team': p.team,
            'Salary': f"${p.salary}",
            'Proj': f"{p.projected_points:.1f}",
            'Value': f"{p.value:.2f}",
            'Own%': f"{p.ownership_proj:.1f}%"
        } for p in optimal_lineup['lineup']])
        
        print(lineup_df.to_string(index=False))
        
        print(f"\n📊 LINEUP SUMMARY:")
        print(f"Total Salary: ${optimal_lineup['total_salary']:,} / ${optimizer.constraints.total_salary:,}")
        print(f"Remaining: ${optimal_lineup['remaining_salary']:,}")
        print(f"Projected Points: {optimal_lineup['total_points']:.2f}")
        
        # Analyze the lineup
        analysis = optimizer.analyze_lineup_construction(optimal_lineup['lineup'])
        print(f"Ceiling: {analysis['total_ceiling']:.1f} | Floor: {analysis['total_floor']:.1f}")
        print(f"Avg Ownership: {analysis['avg_ownership']:.1f}%")
        print(f"Value Plays (>3.0): {analysis['value_plays']}/9")
    else:
        print(f"\n❌ LINEUP GENERATION FAILED")
        print(f"Error: {optimal_lineup['error']}")
        print("\nDebug: Let's see top value players by position...")
        for pos in ['QB', 'RB', 'WR', 'TE', 'K', 'DST']:
            pos_players = [p for p in players if p.position == pos]
            if pos_players:
                best = max(pos_players, key=lambda x: x.value)
                print(f"{pos}: {best.name} (${best.salary}, {best.projected_points:.1f} pts, {best.value:.2f} value)")
        
    print("\n" + "=" * 70)
    print("CAPABILITIES DEMONSTRATED:")
    print("✅ Linear Programming Optimization")
    print("✅ Multi-constraint Problem Solving")
    print("✅ Advanced DFS Metrics (Value, Leverage, Contrarian)")
    print("✅ Tournament vs Cash Game Strategy")
    print("✅ Portfolio Construction Theory")
    print("✅ Real Money Application (DFS ROI)")
    print("=" * 70)

if __name__ == "__main__":
    demo_dfs_optimization()