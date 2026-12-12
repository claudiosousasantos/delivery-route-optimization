import itertools
import math
import numpy as np
import pandas as pd

# ---------- 1. Locations and assumptions ----------
names = np.array(["Depot", "S1", "S2", "S3", "S4", "S5", "S6"])
lat = np.array([-23.5500, -23.5300, -23.5800, -23.5100, -23.5650, -23.5400, -23.6000])
lon = np.array([-46.6300, -46.6100, -46.6600, -46.6500, -46.5900, -46.7000, -46.6200])

ROAD_FACTOR = 1.3
SPEED_KMH = 30
SERVICE_MIN = 8
START_MIN = 8 * 60
COST_PER_KM = 0.80


# ---------- 2. Distance matrix ----------
def haversine_matrix(lat, lon): 
    earth_radius = 6371.0
    phi = np.radians(lat)
    lam = np.radians(lon)
    dphi = phi[:, None] - phi[None, :]
    dlam = lam[:, None] - lam[None, :]
    a = (np.sin(dphi / 2) ** 2
         + np.cos(phi)[:, None] * np.cos(phi)[None, :] * np.sin(dlam / 2) ** 2)
    return 2 * earth_radius * np.arcsin(np.sqrt(a))


D = haversine_matrix(lat, lon) * ROAD_FACTOR

print("DISTANCE MATRIX (km)")
print(pd.DataFrame(D.round(1), index=names, columns=names))


# ---------- 3. Route tools ----------
def route_length(route, D):
    path = np.array([0] + list(route) + [0])
    return D[path[:-1], path[1:]].sum()


def nearest_neighbor(D):
    unvisited = list(range(1, len(D)))
    current = 0
    route = []
    while len(unvisited) > 0:
        best_stop = None
        best_dist = np.inf
        for j in unvisited:
            if D[current, j] < best_dist:
                best_dist = D[current, j]
                best_stop = j
        route.append(best_stop)
        unvisited.remove(best_stop)
        current = best_stop
    return route


def brute_force(D):
    best_route = None
    best_len = np.inf
    for perm in itertools.permutations(range(1, len(D))):
        length = route_length(perm, D)
        if length < best_len:
            best_len = length
            best_route = list(perm)
    return best_route, best_len


def schedule(route, D):
    path = np.array([0] + list(route) + [0])
    legs_km = D[path[:-1], path[1:]]
    travel_min = legs_km / SPEED_KMH * 60
    service_before = np.array([0] + [SERVICE_MIN] * len(route))
    arrival = START_MIN + np.cumsum(travel_min + service_before)
    return path, legs_km, travel_min, arrival


def to_clock(minutes):
    return f"{int(minutes // 60):02d}:{int(minutes % 60):02d}"


def to_minutes(text):
    hours, mins = text.split(":")
    return int(hours) * 60 + int(mins)


# ---------- 4. Build three routes ----------
naive = [1, 2, 3, 4, 5, 6]
nn = nearest_neighbor(D)
best, best_len = brute_force(D)

routes = {"Listed order": naive, "Nearest neighbor": nn, "Best (brute force)": best}

print("\nROUTE COMPARISON")
for label, r in routes.items():
    km = route_length(r, D)
    stops = " -> ".join(["Depot"] + [str(names[i]) for i in r] + ["Depot"])
    print(f"{label:<20} {km:5.1f} km | cost ${km * COST_PER_KM:5.2f} | {stops}")

# ---------- 5. Time windows ----------
deadline_text = {"S1": "09:00", "S2": "09:30", "S3": "09:00", "S4": "10:00", "S5": "10:00", "S6": "10:30"}
deadline = np.full(len(names), np.inf)
for i in range(1, len(names)):
    deadline[i] = to_minutes(deadline_text[str(names[i])])

print("\nSCHEDULES")
for label, r in routes.items():
    path, legs, travel, arrival = schedule(r, D)
    stop_ids = path[1:-1]
    stop_arrivals = arrival[:-1]
    late = np.maximum(stop_arrivals - deadline[stop_ids], 0)

    print(f"\n{label}: back at depot {to_clock(arrival[-1])} "
          f"({arrival[-1] - START_MIN:.0f} min) | late stops: {(late > 0).sum()}")
    for k in range(len(stop_ids)):
        flag = f"LATE by {late[k]:.0f} min" if late[k] > 0 else "ok"
        print(f"   {names[stop_ids[k]]}: arrive {to_clock(stop_arrivals[k])} "
              f"(deadline {deadline_text[str(names[stop_ids[k]])]}) {flag}")

# ---------- 6. Why brute force doesn't scale ----------
print("\nNUMBER OF POSSIBLE ROUTES")
for n_stops in [6, 10, 15, 20]:
    print(f"  {n_stops:>2} stops: {math.factorial(n_stops):,}")