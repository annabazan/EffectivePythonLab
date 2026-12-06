
import ast
import urllib.request
import time
import argparse

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from collections import defaultdict


# ============================================================
# KONFIGURACJA
# ============================================================

GIST_URL = (
    "https://gist.githubusercontent.com/"
    "pamelafox/986163/raw/countryinfo.py"
)

CONTINENT_ORDER = [
    "Asia",
    "Oceania",
    "Europe",
    "Africa",
    "North America",
    "South America",
    "Antarctica"
]


# ============================================================
# POBIERANIE DANYCH Z GIST
# ============================================================

def load_countries():
    """Pobiera listę krajów z Gist i bezpiecznie odczytuje AST."""

    with urllib.request.urlopen(GIST_URL, timeout=20) as response:
        source = response.read().decode("utf-8")

    tree = ast.parse(source)

    for node in tree.body:
        if isinstance(node, ast.Assign):
            if any(
                isinstance(target, ast.Name)
                and target.id == "countries"
                for target in node.targets
            ):
                return ast.literal_eval(node.value)

    raise ValueError("Nie znaleziono listy countries w Gist.")


# ============================================================
# PRZYGOTOWANIE STREF CZASOWYCH
# ============================================================

def prepare_countries(countries):
    """Usuwa niepoprawne i powtarzające się wpisy."""

    result = []
    seen = set()

    for country in countries:
        name = country.get("name", "Unknown")
        continent = country.get("continent", "Unknown")
        zones = country.get("timezones", [])

        valid_zones = []

        for zone_name in zones:
            try:
                ZoneInfo(zone_name)
                if zone_name not in valid_zones:
                    valid_zones.append(zone_name)
            except ZoneInfoNotFoundError:
                continue

        # Niektóre starsze wpisy Gist zawierają błędne
        # lub zduplikowane rekordy.
        key = country.get("code", name)

        if key in seen:
            continue

        seen.add(key)

        if valid_zones:
            result.append({
                "name": name,
                "continent": continent,
                "zones": valid_zones,
                "capital": country.get("capital", "")
            })

    return result


# ============================================================
# AKTUALNA GODZINA
# ============================================================

def display_current_time(countries):
    """Wyświetla czas we wszystkich strefach krajów."""

    grouped = defaultdict(list)

    now = datetime.now(timezone.utc)

    for country in countries:
        grouped[country["continent"]].append(country)

    print("\n" + "=" * 75)
    print(" AKTUALNY CZAS NA ŚWIECIE")
    print(" Moment UTC:", now.strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 75)

    for continent in CONTINENT_ORDER:
        if continent not in grouped:
            continue

        print(f"\n{'#' * 65}")
        print(f" KONTYNENT: {continent.upper()}")
        print(f"{'#' * 65}")

        for country in sorted(
            grouped[continent],
            key=lambda c: c["name"]
        ):
            print(f"\n{country['name']} ({country['capital']})")

            for zone_name in country["zones"]:
                local_time = now.astimezone(
                    ZoneInfo(zone_name)
                )

                print(
                    f"   {zone_name:35} "
                    f"{local_time.strftime('%Y-%m-%d %H:%M:%S %Z')}"
                )


# ============================================================
# OBLICZANIE NAJBLIŻSZEJ PÓŁNOCY
# ============================================================

def next_midnight_utc(zone_name, now_utc):
    """
    Zwraca moment następnej lokalnej północy
    przeliczony na UTC.
    """

    zone = ZoneInfo(zone_name)
    local_now = now_utc.astimezone(zone)

    next_day = local_now.date() + timedelta(days=1)

    local_midnight = datetime(
        next_day.year,
        next_day.month,
        next_day.day,
        0, 0,
        tzinfo=zone
    )

    return local_midnight.astimezone(timezone.utc)


# ============================================================
# SYMULACJA NADCHODZENIA PÓŁNOCY
# ============================================================

def simulate_midnight(countries, speed=3600):
    """
    Wyświetla kraje w kolejności nadejścia północy.

    speed = 1:
        1 sekunda symulacji = 1 sekunda rzeczywista.

    speed = 60:
        1 sekunda symulacji = 1 minuta rzeczywista.

    speed = 3600:
        1 sekunda symulacji = 1 godzina rzeczywista.
    """

    now = datetime.now(timezone.utc)

    events = []

    for country in countries:
        for zone_name in country["zones"]:

            midnight = next_midnight_utc(
                zone_name,
                now
            )

            events.append({
                "time": midnight,
                "country": country["name"],
                "continent": country["continent"],
                "zone": zone_name
            })

    # Sortowanie według momentu nadejścia północy.
    events.sort(key=lambda event: event["time"])

    print("\n" + "=" * 75)
    print(" SYMULACJA NADCHODZENIA PÓŁNOCY")
    print("=" * 75)

    print(f"\nPrzyspieszenie symulacji: {speed}x")
    print("Oczekiwanie na kolejne północe...\n")

    previous_time = now

    for index, event in enumerate(events, start=1):

        event_time = event["time"]

        # Rzeczywista różnica czasu między zdarzeniami.
        real_delay = (
            event_time - previous_time
        ).total_seconds()

        # Przeliczenie czasu rzeczywistego
        # na czas symulacji.
        simulated_delay = max(0, real_delay / speed)

        if simulated_delay > 0:
            time.sleep(simulated_delay)

        local_time = event_time.astimezone(
            ZoneInfo(event["zone"])
        )

        print(
            f"[{index:04}] "
            f"{event['continent']:15} | "
            f"{event['country']:30} | "
            f"{event['zone']:30} | "
            f"{local_time.strftime('%Y-%m-%d %H:%M:%S')}"
        )

        previous_time = event_time

    print("\nSymulacja zakończona.")


# ============================================================
# URUCHOMIENIE
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Zegar światowy i symulacja północy"
    )

    parser.add_argument(
        "--speed",
        type=float,
        default=3600,
        help="Przyspieszenie symulacji (domyślnie 3600)"
    )

    args = parser.parse_args()

    if args.speed <= 0:
        parser.error("--speed musi być większe od zera")

    print("Pobieranie danych z Gist...")

    countries = prepare_countries(
        load_countries()
    )

    print(f"Załadowano {len(countries)} krajów.")

    # Zadanie 1
    display_current_time(countries)

    # Zadanie 2
    input(
        "\nNaciśnij ENTER, aby rozpocząć symulację północy..."
    )

    simulate_midnight(
        countries,
        speed=args.speed
    )


if __name__ == "__main__":
    main()
