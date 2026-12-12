# Delivery Route Optimization

A Python script that plans a one-vehicle delivery route through 6 stops and compares three strategies: the order the stops were listed, a nearest-neighbor shortcut, and the true shortest route found by trying every possible order. It then checks each route against delivery deadlines.

## How it works
1. **Assumptions:** a depot and 6 stops, a road factor of 1.3 applied to straight-line distance, an average speed of 30 km/h, 8 minutes of service at each stop, an 08:00 start, and a cost of $0.80 per km
2. **Distance matrix:** the haversine formula, calculated for every pair of locations at once with NumPy broadcasting, then multiplied by the road factor
3. **Three routes:**
   - *Listed order:* visit the stops as they were listed
   - *Nearest neighbor:* always drive to the closest unvisited stop
   - *Brute force:* try all 720 possible orders and keep the shortest
4. **Compare** each route's distance and cost
5. **Check deadlines:** schedule each route (travel time plus service time), report the arrival time at every stop, and flag late stops
6. **Show why brute force doesn't scale:** the number of possible routes grows factorially with the number of stops

## Example results (sample data)

| Strategy | Distance | Cost | Back at depot | Late stops |
|----------|----------|------|---------------|------------|
| Listed order | 71.2 km | $56.99 | 11:10 | 3 (S3, S5, S6) |
| Nearest neighbor | 44.2 km | $35.38 | 10:16 | 1 (S3, 56 min late) |
| Best (brute force) | 43.9 km | $35.14 | 10:15 | 0 |

- **Best route:** Depot → S1 → S3 → S5 → S2 → S6 → S4 → Depot. It's 38% shorter than the listed order, and saves 54 minutes and $21.85 for one day
- **Nearest neighbor** is only 0.3 km (0.7%) longer than the best route, but it reaches S3 56 minutes after its deadline, because it doesn't know about deadlines

| Stops | Possible routes |
|-------|-----------------|
| 6 | 720 |
| 10 | 3,628,800 |
| 15 | 1,307,674,368,000 |
| 20 | 2,432,902,008,176,640,000 |

## How to run
```bash
python route_optimization.py
```

## What I learned
- Building a distance matrix between every pair of points with NumPy broadcasting (`phi[:, None] - phi[None, :]`)
- The traveling salesman problem: the shortest route that visits every stop once
- A greedy heuristic (nearest neighbor) vs an exact method (brute force), and the trade-off between speed and quality
- Trying every order with `itertools.permutations`
- Why brute force breaks down: the number of routes grows as n factorial
- Reading each leg of a route out of the matrix with indexing (`D[path[:-1], path[1:]]`)
- Calculating arrival times with `np.cumsum` and checking deadlines with `np.maximum(arrival - deadline, 0)`
- Keeping assumptions as named constants at the top of the script

## Limitations
- **A teaching example, not a routing product.** All locations and deadlines are made up.
- Distances are straight-line times 1.3, not real roads, and the matrix is symmetric, so there are no one-way streets or traffic.
- The "best" route is the *shortest*. Deadlines are checked afterwards and aren't part of the search. In this data the shortest route happens to meet every deadline, but that isn't guaranteed.
- One vehicle, with no capacity limits and no breaks.
- Brute force is only practical for about 10 stops or fewer. Larger problems use heuristics and solvers.

## Dependencies
Requires NumPy and pandas:
```bash
pip install numpy pandas
```
