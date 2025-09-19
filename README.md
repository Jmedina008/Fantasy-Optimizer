# DFS Lineup Optimizer 💰

**"Stop picking your favorite players. Start building optimal lineups."**

Built by someone who got tired of losing money to people who understood that Daily Fantasy Sports isn't about picking the best players - it's about finding the best values and constructing mathematically optimal lineups within salary constraints.

If you've ever finished 2,847th out of 3,000 entries in a GPP because you rostered three studs and filled the rest with minimum-salary scrubs, this tool is for you.

## 🎯 What This Actually Solves

### The Real DFS Problem
Most people approach DFS like traditional fantasy - pick the players you think will score the most points. But DFS has a **salary cap constraint** that changes everything. The winning strategy isn't about picking the highest scorers; it's about:

- **Finding mispriced players** where the salary is too low for the production
- **Maximizing total lineup points** within the salary cap, not individual player points  
- **Balancing floor vs ceiling** depending on contest type (cash vs GPP)
- **Understanding ownership** to find contrarian plays that separate you from the field

### What This Optimizer Does
```
❌ "Let me roster Mahomes, McCaffrey, and Kupp" (goes $15K over cap)
✅ "Let me find the optimal combination of 9 players under $50K salary cap"

❌ Picking players by name recognition
✅ Picking players by points-per-dollar value

❌ Building one lineup and hoping for the best  
✅ Generating multiple optimal lineups for tournament play
```

## 🏆 Core Features

### 💡 Mathematical Optimization
- **Constraint Programming**: Solve the salary cap + position requirements optimization problem
- **Value-Based Selection**: Calculate points per $1000 salary for true player value
- **Multiple Lineup Generation**: Build diverse lineups for large tournament entries
- **Contest-Specific Strategy**: Different approaches for cash games vs tournaments

### 📊 Advanced DFS Metrics
- **Value Score**: The most important DFS metric (points per dollar)
- **Leverage Score**: How much better a player is than similarly-priced options
- **Contrarian Score**: High ceiling players with low expected ownership
- **Ceiling/Floor Analysis**: Risk assessment for different contest types

### 🎮 Real-World Application
- **Salary Cap Optimization**: Maximize points within $50K DraftKings constraint
- **Position Requirements**: Automatically handle QB/RB/WR/TE/K/DST requirements
- **Flex Strategy**: Optimal RB/WR/TE selection for the flex position
- **Bankroll Management**: Build lineups designed to be profitable long-term

## 🛠️ Technical Stack

### Optimization Engine
- **Python 3.8+** - Core optimization algorithms
- **pandas/numpy** - Data processing and mathematical operations
- **scipy** - Advanced optimization functions
- **Custom Algorithms** - Greedy and brute-force lineup construction

### DFS-Specific Logic
- **Constraint Handling** - Salary cap and position requirements
- **Multi-objective Optimization** - Balance value, ceiling, and ownership
- **Portfolio Theory** - Diversification across multiple lineups
- **Game Theory** - Contrarian play identification

## 📁 Project Structure

```
dfs_optimizer/
├── src/
│   └── dfs_optimizer.py          # Advanced multi-algorithm optimizer
├── optimizers/                   # Different optimization approaches
├── analysis/                     # Lineup analysis and backtesting
├── data/                        # Player pools and historical data
├── dfs_demo.py                  # Working demo with real lineup
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🔧 Quick Start

### Prerequisites
- Python 3.8+
- Basic understanding of DFS rules (salary cap, position requirements)

### Installation & Demo

1. **Clone and setup**
   ```bash
   git clone [your-repo-url]
   cd dfs_optimizer
   pip install -r requirements.txt
   ```

2. **Run the working demo**
   ```bash
   python dfs_demo.py
   ```

3. **See it build an optimal lineup**
   ```
   💰 DFS LINEUP OPTIMIZER - ACTUALLY BUILT TO WIN
   "Math beats gut feelings. Value beats names. Bankroll beats ego."
   
   🏆 LINEUP ANALYSIS
   ============================================================
           Player Pos Team Salary Proj Value
       Geno Smith  QB  SEA $6,200 18.2  2.94
     Travis Kelce  TE   KC $7,200 15.5  2.15
   Daniel Carlson   K   LV $4,800  8.2  1.71
           SF DST DST   SF $3,200  8.0  2.50
    Austin Ekeler  RB  LAC $7,600 17.8  2.34
   
   💰 SALARY BREAKDOWN:
   Total Used: $49,600 / $50,000 ✓
   Total Points: 113.3
   Avg Value: 2.28 pts per $1K
   ```

## 📈 What The Demo Shows

### Strategic Lineup Construction
The optimizer doesn't just pick the highest-projected players - it finds the **optimal combination**:

- **Geno Smith over Josh Allen**: Smith at $6,200 provides better value (2.94) than Allen at $8,000 (2.81)
- **Salary Efficiency**: Uses $49,600 of $50,000 (99.2% utilization) 
- **Balanced Build**: Mix of value plays and reliable producers
- **Real DFS Logic**: Demonstrates actual decision-making process DFS winners use

### Advanced Analytics
```bash
🎯 STRATEGY ANALYSIS:
Value Plays (≥3.0): 0/9
Premium Plays (≥$8K): 0/9
💡 DFS STRATEGY NOTES:
⚖️ Balanced build - versatile approach
```

The tool analyzes lineup construction like a DFS professional, showing whether you're building for cash games (value-heavy) or tournaments (star-heavy).

## 🧠 The DFS Math Behind It

### Why This Approach Works

**Traditional Fantasy Thinking:**
```
"I want the highest scoring players"
Result: Mahomes (22 pts) + McCaffrey (19 pts) + ... = Salary cap destroyed
```

**DFS Optimization Thinking:**
```
"I want the highest total points within salary constraints"
Result: Optimal combination of 9 players = Competitive lineup under cap
```

### Value vs. Points Example
```
Player A: $8,000 salary, 20 projected points = 2.50 value
Player B: $6,000 salary, 16 projected points = 2.67 value

Player B is the better DFS play despite lower points!
The $2,000 savings can be used to upgrade elsewhere.
```

## 🎲 Contest Strategy Integration

### Cash Games vs GPPs
The optimizer understands that DFS strategy changes based on contest type:

**Cash Games (50/50s, Double-ups):**
- Focus on high-floor, consistent players
- Minimize risk, maximize value
- Beat ~50% of field to cash

**GPPs (Tournaments):**
- Focus on high-ceiling, boom-or-bust players
- Accept more risk for upside
- Need to finish top 10-20% to profit significantly

### Ownership Considerations
```python
# Contrarian score calculation
player.contrarian_score = player.ceiling / max(player.ownership_proj, 1.0)
```

The tool identifies low-owned players with high upside - exactly what you need to separate from the field in large tournaments.

## 🏆 Portfolio Impact

This project demonstrates skills that are **directly valuable** in several industries:

### Sports Betting & DFS Industry
- **Quantitative Analysis**: Mathematical approach to player valuation
- **Constraint Optimization**: Real-world application of operations research
- **Risk Management**: Portfolio theory applied to lineup construction
- **Profit Optimization**: ROI-focused decision making

### Financial Services
- **Portfolio Optimization**: Same mathematical principles as asset allocation
- **Risk/Return Analysis**: Balancing ceiling vs floor considerations  
- **Constraint Programming**: Working within regulatory/capital constraints
- **Quantitative Research**: Data-driven investment strategies

### Data Science Applications
- **Multi-objective Optimization**: Balancing competing objectives
- **Feature Engineering**: Creating value metrics from raw data
- **Algorithm Development**: Custom optimization approaches
- **Performance Analysis**: Backtesting and strategy evaluation

## 🔄 Advanced Features (In Progress)

### Multi-Algorithm Optimization
- **Greedy Algorithm**: Fast lineup generation (current demo)
- **Brute Force**: Exhaustive search for smaller player pools
- **Linear Programming**: True mathematical optimization
- **Genetic Algorithm**: Evolution-based lineup discovery

### Bankroll Management
- **Kelly Criterion**: Optimal bet sizing for long-term growth
- **Risk of Ruin**: Probability analysis for different strategies
- **Variance Analysis**: Understanding luck vs. skill in results

### Real-Time Integration
- **Live Odds Integration**: Incorporate betting market data
- **Injury News Processing**: Adjust lineups for late-breaking news
- **Ownership Projections**: Estimate public roster percentages

## 💡 The Bottom Line

I built this because DFS separates people who understand math from people who think they understand football. The winners aren't necessarily the best at predicting who scores touchdowns - they're the best at:

1. **Finding value** in mispriced players
2. **Building optimal combinations** within constraints  
3. **Managing risk** across multiple lineups
4. **Thinking in probabilities** rather than certainties

This isn't about getting lucky one week. It's about having a systematic, mathematical approach that works over the long term. The kind of approach that turns DFS from gambling into investing.

**"In DFS, the house edge isn't built into the game - it's built into most players' strategies."**

---

*Built by someone who learned that consistently winning at DFS requires treating it like quantitative finance, not fantasy football.*

**📞 Contact**: joshmedina008@gmail.com | [GitHub: Jmedina008](https://github.com/Jmedina008)